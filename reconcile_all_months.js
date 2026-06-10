const fs = require('fs');

function parseCSVLine(line) {
    if (!line) return [];
    const result = [];
    let current = '';
    let inQuotes = false;
    for (let i = 0; i < line.length; i++) {
        const char = line[i];
        if (char === '"') {
            if (inQuotes && line[i + 1] === '"') {
                current += '"';
                i++;
            } else {
                inQuotes = !inQuotes;
            }
        } else if (char === ',' && !inQuotes) {
            result.push(current.trim());
            current = '';
        } else {
            current += char;
        }
    }
    result.push(current.trim());
    return result;
}

function normalizeAmount(amt) {
    if (!amt) return 0;
    const clean = amt.replace(/[^\d.-]/g, '');
    return parseFloat(clean) || 0;
}

function loadFileData(filePath) {
    const lines = fs.readFileSync(filePath, 'utf8').split('\n');
    let headerLineIndex = -1;
    for (let i = 0; i < lines.length; i++) {
        if (lines[i].includes('SR #') && lines[i].includes('P.O NUMBER')) {
            headerLineIndex = i;
            break;
        }
    }
    
    if (headerLineIndex === -1) return [];
    
    const header = parseCSVLine(lines[headerLineIndex]);
    const data = [];
    for (let i = headerLineIndex + 1; i < lines.length; i++) {
        const cols = parseCSVLine(lines[i]);
        if (cols.length < 2) continue; // Skip empty
        const obj = {};
        header.forEach((h, idx) => {
            if (h) obj[h] = cols[idx];
        });
        data.push(obj);
    }
    return data;
}

const filePaths = [
    'c:\\Users\\SL LAPTOP\\Desktop\\Ainy\\Customer Complaints & Payment Status 2026 jan.csv',
    'c:\\Users\\SL LAPTOP\\Desktop\\Ainy\\Customer Complaints & Payment Status 2026 feb.csv',
    'c:\\Users\\SL LAPTOP\\Desktop\\Ainy\\Customer Complaints & Payment Status 2026 ainy_updatedmarch.csv',
    'c:\\Users\\SL LAPTOP\\Desktop\\Ainy\\Customer Complaints & Payment Status 2026 ainy_updatedApril.csv'
];

const globalPOInfo = {};

filePaths.forEach((path, fileIdx) => {
    const data = loadFileData(path);
    const monthNames = ['January', 'February', 'March', 'April'];
    const monthName = monthNames[fileIdx];
    
    data.forEach(row => {
        const po = (row['P.O NUMBER'] || '').trim();
        if (!po || po === 'N/A' || po === '??') return;
        
        if (!globalPOInfo[po]) globalPOInfo[po] = { individualAmounts: new Set(), totalSum: 0, foundIn: new Set() };
        
        const qAmt = normalizeAmount(row['QUOTATION AMOUNT']);
        const iAmt = normalizeAmount(row['INVOICE AMOUNT']);
        
        if (qAmt > 0) globalPOInfo[po].individualAmounts.add(qAmt.toFixed(2));
        if (iAmt > 0) globalPOInfo[po].individualAmounts.add(iAmt.toFixed(2));
        
        globalPOInfo[po].totalSum += qAmt; // Assuming qAmt as primary for sum
        globalPOInfo[po].foundIn.add(monthName);
    });
});

const fastAinPath = 'c:\\Users\\SL LAPTOP\\Desktop\\Ainy\\FastAin.csv';
const fastAinLines = fs.readFileSync(fastAinPath, 'utf8').split('\n').filter(l => l.trim());
const fastAinHeader = parseCSVLine(fastAinLines[0]);
const fastAinData = fastAinLines.slice(1).map(line => {
    const cols = parseCSVLine(line);
    const obj = {};
    fastAinHeader.forEach((h, i) => obj[h] = cols[i]);
    return obj;
});

const allMatched = [];
const allMissing = [];

fastAinData.forEach(row => {
    const po = (row['Number'] || '').trim();
    const amt = normalizeAmount(row['Amount']);
    const matchedAmt = normalizeAmount(row['Matched Amount']);
    
    const amtStr = amt.toFixed(2);
    const matchedAmtStr = matchedAmt.toFixed(2);
    
    const info = globalPOInfo[po];
    let found = false;
    let months = '';
    
    if (info) {
        if (info.individualAmounts.has(amtStr) || info.individualAmounts.has(matchedAmtStr) || Math.abs(info.totalSum - amt) < 1) {
            found = true;
            months = Array.from(info.foundIn).join(' & ');
        }
    }
    
    if (found) {
        allMatched.push({ ...row, 'Found In': months });
    } else {
        allMissing.push(row);
    }
});

function writeCSV(filename, data, includeFoundIn = false) {
    if (data.length === 0) {
        fs.writeFileSync(filename, 'No records.\n');
        return;
    }
    const header = includeFoundIn ? ['Found In', ...fastAinHeader] : fastAinHeader;
    const lines = [header.join(',')];
    data.forEach(row => {
        lines.push(header.map(h => {
            let val = row[h] || '';
            if (val.includes(',') || val.includes('"')) {
                val = `"${val.replace(/"/g, '""')}"`;
            }
            return val;
        }).join(','));
    });
    fs.writeFileSync(filename, lines.join('\n'));
}

writeCSV('c:\\Users\\SL LAPTOP\\Desktop\\Ainy\\FastAin_All_Missing_Records.csv', allMissing);
writeCSV('c:\\Users\\SL LAPTOP\\Desktop\\Ainy\\FastAin_All_Matched_Records.csv', allMatched, true);

console.log(`Summary:`);
console.log(`- Matched: ${allMatched.length}`);
console.log(`- Missing: ${allMissing.length}`);
