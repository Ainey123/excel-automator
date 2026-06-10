const fs = require('fs');
const readline = require('readline');

const files = [
    { month: "JANUARY", name: "Customer_Complaints___Payment_Status_2026freshJanuary.csv" },
    { month: "FEBRUARY", name: "Customer Complaints & Payment Status 2026 feb.csv" },
    { month: "MARCH", name: "Customer Complaints & Payment Status 2026 ainy_updatedmarch.csv" },
    { month: "APRIL", name: "Customer Complaints & Payment Status 2026 ainy_updatedApril.csv" }
];

const outputFile = "PO_pending.csv";

// Helper function to split CSV line, handling quotes correctly
function parseCsvLine(text) {
    const re = /,"/g;
    const re2 = /",/g;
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

function escapeCsvField(field) {
    if (field === undefined || field === null) return '';
    field = String(field);
    if (field.includes(',') || field.includes('"') || field.includes('\n')) {
        field = field.replace(/"/g, '""');
        return `"${field}"`;
    }
    return field;
}

async function processFiles() {
    let outputData = [];
    let masterHeader = null;

    for (let { month, name } of files) {
        if (!fs.existsSync(name)) {
            console.log(`File not found: ${name}`);
            continue;
        }

        const fileStream = fs.createReadStream(name, { encoding: 'utf-8' });
        const rl = readline.createInterface({
            input: fileStream,
            crlfDelay: Infinity
        });

        let header = null;
        let complainStatusIdx = -1;
        let poNumberIdx = -1;
        let completionCertIdx = -1;
        
        let monthRowAdded = false;

        for await (const line of rl) {
            if (!line.trim()) continue;

            const row = parseCsvLine(line);
            
            if (!header) {
                // Check if this line contains "COMPLAIN STATUS"
                if (row.some(cell => cell.toLowerCase().includes('complain status'))) {
                    header = row;
                    if (!masterHeader) masterHeader = header;
                    
                    complainStatusIdx = header.findIndex(h => h.toLowerCase().includes('complain status'));
                    poNumberIdx = header.findIndex(h => h.toLowerCase().includes('p.o number'));
                    completionCertIdx = header.findIndex(h => h.toLowerCase().includes('completion certification'));
                    
                    console.log(`${month} indices: ComplainStatus=${complainStatusIdx}, PONumber=${poNumberIdx}, CompletionCert=${completionCertIdx}`);
                    continue;
                } else {
                    continue; // Skip lines until header
                }
            }
            
            if (complainStatusIdx === -1 || poNumberIdx === -1 || completionCertIdx === -1) continue;
            
            if (row.length <= Math.max(complainStatusIdx, poNumberIdx, completionCertIdx)) continue;
            
            const complainStatus = (row[complainStatusIdx] || '').trim().toLowerCase();
            const poNumber = (row[poNumberIdx] || '').trim().toLowerCase();
            const completionCert = (row[completionCertIdx] || '').trim().toLowerCase();
            
            // PO PENDING: Invoice Ready + Received + PO Number is N/A
            if (complainStatus === 'invoice ready' && completionCert === 'received' && (poNumber === 'n/a' || poNumber === '')) {
                if (!monthRowAdded) {
                    outputData.push([month]);
                    outputData.push(masterHeader);
                    monthRowAdded = true;
                }
                outputData.push(row);
            }
        }
    }

    // Write to output file
    const csvContent = outputData.map(row => row.map(escapeCsvField).join(',')).join('\n');
    fs.writeFileSync(outputFile, csvContent);
    console.log(`Output written to ${outputFile}`);
}

processFiles().catch(console.error);