const fs = require('fs');
const readline = require('readline');

const file = "Customer Complaints & Payment Status 2026 ainy_updatedApril.csv";

const counts = {
    "APPROVAL WAITING": 0,
    "PO PENDING": 0,
    "PAYMENT PENDING": 0,
    "COMPLETIONS PENDING": 0,
    "QUOTATION PENDING": 0
};

function parseCsvLine(text) {
    let result = [];
    let start = 0;
    let inQuotes = false;
    for (let i = 0; i < text.length; i++) {
        if (text[i] === '"') {
            inQuotes = !inQuotes;
        } else if (text[i] === ',' && !inQuotes) {
            let val = text.substring(start, i);
            if (val.startsWith('"') && val.endsWith('"') && val.length > 1) {
                val = val.substring(1, val.length - 1);
            }
            result.push(val);
            start = i + 1;
        }
    }
    let val = text.substring(start);
    if (val.startsWith('"') && val.endsWith('"') && val.length > 1) {
        val = val.substring(1, val.length - 1);
    }
    result.push(val);
    return result;
}

async function countApril() {
    const fileStream = fs.createReadStream(file, { encoding: 'utf-8' });
    const rl = readline.createInterface({
        input: fileStream,
        crlfDelay: Infinity
    });

    let header = null;
    let complainStatusIdx = -1;
    let poNumberIdx = -1;
    let completionCertIdx = -1;
    let approvalStatusIdx = -1;

    for await (const line of rl) {
        if (!line.trim()) continue;

        const row = parseCsvLine(line);
        
        if (!header) {
            // Check if this line contains "COMPLAIN STATUS"
            if (row.some(cell => cell.toLowerCase().includes('complain status'))) {
                header = row;
                complainStatusIdx = header.findIndex(h => h.toLowerCase().includes('complain status'));
                poNumberIdx = header.findIndex(h => h.toLowerCase().includes('p.o number'));
                completionCertIdx = header.findIndex(h => h.toLowerCase().includes('completion certification'));
                approvalStatusIdx = header.findIndex(h => h.toLowerCase().includes('approval status'));
                continue;
            } else {
                continue; // Skip lines until header
            }
        }
        
        if (complainStatusIdx === -1) continue;
        
        if (row.length <= complainStatusIdx) continue;
        
        const complainStatus = (row[complainStatusIdx] || '').trim().toLowerCase();
        const poNumber = poNumberIdx >= 0 && row.length > poNumberIdx ? (row[poNumberIdx] || '').trim().toLowerCase() : '';
        const completionCert = completionCertIdx >= 0 && row.length > completionCertIdx ? (row[completionCertIdx] || '').trim().toLowerCase() : '';
        const approvalStatus = approvalStatusIdx >= 0 && row.length > approvalStatusIdx ? (row[approvalStatusIdx] || '').trim().toLowerCase() : '';
        
        // APPROVAL WAITING: completion received and (PO N/A or approval pending)
        if (completionCert === 'received' && (poNumber === 'n/a' || poNumber === '' || approvalStatus === 'pending')) {
            counts["APPROVAL WAITING"]++;
        }
        
        // PO PENDING: Invoice Ready + Received + PO Number is N/A
        if (complainStatus === 'invoice ready' && completionCert === 'received' && (poNumber === 'n/a' || poNumber === '')) {
            counts["PO PENDING"]++;
        }
        
        // PAYMENT PENDING
        if (complainStatus === 'payment pending') {
            counts["PAYMENT PENDING"]++;
        }
        
        // COMPLETIONS PENDING
        if (complainStatus === 'completions pending') {
            counts["COMPLETIONS PENDING"]++;
        }
        
        // QUOTATION PENDING
        if (complainStatus === 'quotation pending') {
            counts["QUOTATION PENDING"]++;
        }
    }

    console.log('April counts:');
    for (const [status, count] of Object.entries(counts)) {
        console.log(`${status}: ${count}`);
    }
}

countApril().catch(console.error);