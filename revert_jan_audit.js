const fs = require('fs');

const csvPath = 'C:/Users/SL LAPTOP/Desktop/Ainy/Customer Complaints & Payment Status 2026 jan.csv';

const allCorrections = [
    { sr: '13', status: 'Closed', remarks: 'WORK COMPLETED AND CLOSED' },
    { sr: '44', date: '9-Jan-26', subject: 'RE: Wiring Required For Shifting 01 NVR Camera At Roof Top- Badami Bagh Branch Lahore - 0041', city: 'Lahore', region: 'Central', client: 'BAL', branch: 'Badami Bagh Branch Lahore', code: '41', service: 'Electric (CCTV Wiring)', poc: 'Mazhar Iqbal- 0307-4165527', fes_poc: 'Abdul Manan- 03004545280', status: 'Approval Waiting', remarks: 'QUOTATION SENT JAN 9. AWAITING APPROVAL. RECORD WAS BLANK IN CSV.' },
    { sr: '51', status: 'Closed', remarks: 'WORK COMPLETED AND CLOSED PER EMAIL JAN 12. TICKET RESOLVED AND CLOSED.' },
    { sr: '103', status: 'Invoice Ready', remarks: 'QUOTATION APPROVED BY MUHAMMAD ASIF JAN 22. WORK COMPLETED FEB 11.' },
    { sr: '104', status: 'Approval Waiting', remarks: 'ESTIMATE FOR RS 304900 REQUESTED ON JAN 21. AWAITING APPROVAL.' },
    { sr: '125', date: '27-Jan-26', subject: 'RE: PMT Repair required - Mall Building Saddar Rawalpindi', city: 'Rawalpindi', region: 'North', client: 'BAL', branch: 'Saddar Rawalpindi (Mall Building)', code: '6054', service: 'Electric (PMT Repair)', poc: 'Ali Afzal Wattoo- 0300-8096117', fes_poc: 'Abdul Manan- 03004545280', status: 'Approval Waiting', remarks: 'Quotation sent on March 18. Awaiting approval.' },
    { sr: '127', date: '28-Jan-26', subject: 'RE: Electricity is Fluctuated of Wahdar Road BR154', city: 'Lahore', region: 'Central', client: 'DIB', branch: 'Wahdar Road Branch', code: '154', service: 'Electric (60Amp Breaker)', poc: 'Imran Zaka', fes_poc: 'Abdul Manan- 03004545280', status: 'Approval Waiting', remarks: 'Quotation sent on Feb 2. Awaiting approval.' },
    { sr: '130', status: 'Closed', remarks: 'WORK COMPLETED AND CLOSED PER EMAIL JAN 30' },
    { sr: '131', status: 'Approval Waiting', remarks: 'QUOTATION APPROVED BY MUHAMMAD ASIF ON JAN 28. PO INITIATION REQUESTED.' },
    { sr: '135', date: '18-Feb-26', status: 'Approval Waiting', remarks: 'QUOTATION SENT ON FEB 18. AWAITING APPROVAL.' },
    { sr: '137', status: 'Payment pending', remarks: 'INVOICE FES-UBL-1396 ISSUED. WAITING FOR PAYMENT (CONFIRMED MAY 8).' },
    { sr: '138', status: 'Inprocess', remarks: 'WORK IN PROGRESS PER EMAIL JAN 30. URGENT INSTALLATION REQUESTED.' }
];

const cdmRecords = [
    { sr: '121A', date: '28-Jan-26', subject: 'CDM Phase-II Project (Electrical & Networking)', city: 'Gujranwala', region: 'Central', client: 'BAL', branch: 'Royal Palm City Branch', code: '0865', service: 'Electric', poc: 'Ali Raza- 0305-7805026', fes_poc: 'Abdul Manan- 03004545280', status: 'Invoice Ready', remarks: 'WORK COMPLETED AND CONFIRMED BY BOM' },
    { sr: '121B', date: '28-Jan-26', subject: 'CDM Phase-II Project (Electrical & Networking)', city: 'Gujranwala', region: 'Central', client: 'BAL-Islamic', branch: 'DC Colony Branch', code: '5705', service: 'Electric', poc: 'M Bilawal Iqbal- 0344-6078075', fes_poc: 'Abdul Manan- 03004545280', status: 'Invoice Ready', remarks: 'WORK COMPLETED AND CONFIRMED BY BOM' },
    { sr: '121C', date: '30-Jan-26', subject: 'CDM Phase-II Project (Electrical & Networking)', city: 'Lahore', region: 'Central', client: 'BAL', branch: 'Islampura Branch', code: '0277', service: 'Electric', poc: 'Sibtain Haider- IP 02772', fes_poc: 'Abdul Manan- 03004545280', status: 'Invoice Ready', remarks: 'WORK COMPLETED AND CONFIRMED BY BOM' },
    { sr: '121D', date: '30-Jan-26', subject: 'CDM Phase-II Project (Electrical & Networking)', city: 'Lahore', region: 'Central', client: 'BAL-IBG', branch: 'Chowk Shah Alam Branch', code: '5542', service: 'Electric', poc: 'Usman Saeed- 0300-4966226', fes_poc: 'Abdul Manan- 03004545280', status: 'Invoice Ready', remarks: 'WORK COMPLETED AND CONFIRMED BY BOM' }
];

function revertFile() {
    try {
        const content = fs.readFileSync(csvPath, 'utf8');
        const lines = content.split('\n');
        const header = lines[0];
        const originalData = [];
        
        // Re-extract the original 177 rows (ignoring any recent direct edits)
        for (let i = 1; i < lines.length; i++) {
            const line = lines[i].trim();
            if (!line || line.includes('###') || line.includes('STATUS,QTY')) continue;
            if (/^\d+[,"]/.test(line)) {
                originalData.push(line);
                if (originalData.length === 177) break;
            }
        }

        // Re-create the Verified section
        const verifiedLines = [];
        allCorrections.forEach(corr => {
            const row = originalData.find(r => r.startsWith(corr.sr + ','));
            if (row) {
                const parts = row.split(/,(?=(?:(?:[^"]*"){2})*[^"]*$)/);
                while (parts.length < 45) parts.push('');
                if (corr.date) parts[1] = corr.date;
                if (corr.subject) parts[2] = corr.subject;
                if (corr.city) parts[3] = corr.city;
                if (corr.region) parts[4] = corr.region;
                if (corr.client) parts[5] = corr.client;
                if (corr.branch) parts[6] = corr.branch;
                if (corr.code) parts[7] = corr.code;
                if (corr.service) parts[8] = corr.service;
                if (corr.poc) parts[9] = corr.poc;
                if (corr.fes_poc) parts[10] = corr.fes_poc;
                parts[11] = corr.status;
                parts[42] = corr.remarks;
                verifiedLines.push(parts.join(','));
            }
        });

        const row121 = originalData.find(r => r.startsWith('121,'));
        const template = row121 ? row121.split(/,(?=(?:(?:[^"]*"){2})*[^"]*$)/) : new Array(45).fill('N/A');
        cdmRecords.forEach(nr => {
            const row = [...template];
            row[0] = nr.sr; row[1] = nr.date; row[2] = nr.subject; row[3] = nr.city; row[4] = nr.region;
            row[5] = nr.client; row[6] = nr.branch; row[7] = nr.code; row[8] = nr.service;
            row[9] = nr.poc; row[10] = nr.fes_poc; row[11] = nr.status; row[42] = nr.remarks;
            verifiedLines.push(row.join(','));
        });

        let newContent = header + '\n' + originalData.join('\n') + '\n\n\n\n### VERIFIED & UPDATED RECORDS ###' + ','.repeat(40) + '\n' + verifiedLines.join('\n') + '\n\n\n\n';

        const counts = { total: originalData.length + cdmRecords.length, inProgress: 0, quotationPending: 0, approvalWaiting: 0, cancel: 0, completionsPending: 0, invoiceReady: 0, paymentPending: 0, paymentReceived: 0, closed: 0 };
        originalData.forEach(row => {
            const parts = row.split(/,(?=(?:(?:[^"]*"){2})*[^"]*$)/);
            if (parts.length > 11) {
                const sr = parts[0].trim().replace(/"/g, '');
                let status = parts[11].trim().toLowerCase();
                const corr = allCorrections.find(c => c.sr === sr);
                if (corr) status = corr.status.toLowerCase();
                if (status.includes('inprogress') || status.includes('inprocess')) counts.inProgress++;
                else if (status.includes('quotation pending')) counts.quotationPending++;
                else if (status.includes('approval waiting')) counts.approvalWaiting++;
                else if (status.includes('cancel')) counts.cancel++;
                else if (status.includes('completions pending')) counts.completionsPending++;
                else if (status.includes('invoice ready') || status.includes('invoice sent')) counts.invoiceReady++;
                else if (status.includes('payment pending')) counts.paymentPending++;
                else if (status.includes('payment received')) counts.paymentReceived++;
                else if (status.includes('closed') || status.includes('resolved')) counts.closed++;
            }
        });
        cdmRecords.forEach(() => counts.invoiceReady++);

        newContent += ',DATE,STATUS,QTY' + ','.repeat(40) + '\n';
        newContent += `,,TOTAL COMPLAINS,${counts.total}\n,,INPROCESS COMPLAINS,${counts.inProgress}\n,,QUOTATION PENDING,${counts.quotationPending}\n,,APPROVAL WAITING,${counts.approvalWaiting}\n,,CANCEL COMPLAINS,${counts.cancel}\n,,COMPLETIONS PENDING,${counts.completionsPending}\n,,INVOICE READY BUT PO PENDING,${counts.invoiceReady}\n,,PAYMENT PENDING,${counts.paymentPending}\n,,PAYMENT RECEIVED,${counts.paymentReceived}\n,,RESOLVED/CLOSED,${counts.closed}\n`;

        fs.writeFileSync(csvPath, newContent);
        console.log('January CSV reverted to Original + Verified Section format.');
    } catch (err) { console.error(err); }
}
revertFile();
