const fs = require('fs');
const readline = require('readline');

const files = [
    { month: "JANUARY", name: "Customer_Complaints___Payment_Status_2026freshJanuary.csv" },
    { month: "FEBRUARY", name: "Customer Complaints & Payment Status 2026 feb.csv" },
    { month: "MARCH", name: "Customer Complaints & Payment Status 2026 ainy_updatedmarch.csv" },
    { month: "APRIL", name: "Customer Complaints & Payment Status 2026 ainy_updatedApril.csv" }
];

const outputFile = "Approval waiting.csv";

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
        let compCertIdx = -1;
        let poIdx = -1;
        let appStatusIdx = -1;
        
        let monthRowAdded = false;

        for await (const line of rl) {
            if (!line.trim()) continue;

            const row = parseCsvLine(line);
            
            if (!header) {
                header = row;
                if (!masterHeader) masterHeader = header;
                
                compCertIdx = header.findIndex(h => h.toLowerCase().includes('completion certification'));
                poIdx = header.findIndex(h => h.toLowerCase().includes('p.o number'));
                appStatusIdx = header.findIndex(h => h.toLowerCase().includes('approval status'));
                
                console.log(`${month} indices: CompCert=${compCertIdx}, PO=${poIdx}, AppStatus=${appStatusIdx}`);
                continue;
            }
            
            if (compCertIdx === -1 || poIdx === -1 || appStatusIdx === -1) continue;
            
            if (row.length <= compCertIdx || row.length <= poIdx) continue;
            
            const compCert = (row[compCertIdx] || '').trim().toLowerCase();
            const poNum = (row[poIdx] || '').trim().toLowerCase();
            const appStatus = (row[appStatusIdx] || '').trim().toLowerCase();
            
            if (compCert === 'received') {
                if (poNum === 'n/a' || poNum === '' || appStatus === 'pending' || poNum.includes('pending') || poNum === '??') {
                    if (!monthRowAdded) {
                        let mRow = new Array(masterHeader.length).fill("");
                        mRow[0] = month;
                        outputData.push(mRow);
                        outputData.push(header);
                        monthRowAdded = true;
                    }
                    outputData.push(row);
                }
            }
        }
    }

    const csvContent = outputData.map(row => row.map(escapeCsvField).join(',')).join('\n');
    fs.writeFileSync(outputFile, csvContent, 'utf-8');
    console.log(`Successfully written to ${outputFile}`);
}

processFiles().catch(console.error);
