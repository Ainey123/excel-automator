const fs = require('fs');

const csvPath = 'C:/Users/SL LAPTOP/Desktop/Ainy/Customer Complaints & Payment Status 2026 feb.csv';

const allCorrections = [
    { sr: '73', status: 'Invoice Ready', remarks: 'WORK COMPLETED AND CONFIRMED BY BOM ON FEB 3. CSV INCORRECTLY SHOWED WAITING FOR APPROVAL.' },
    { sr: '23', status: 'Payment Received', remarks: 'CONSOLIDATED RECORD. PAYMENT OF RS. 79,710 RECEIVED ON MARCH 26 VIA ONLINE TRANSFER.' },
    { sr: '94', status: 'Duplicate', remarks: 'DUPLICATE OF SR # 23. CONSOLIDATED IN AUDIT.' },
    { sr: '64', status: 'Duplicate', remarks: 'DUPLICATE OF SR # 49. MARKED AS CANCELLED IN ORIGINAL LOG.' },
    { sr: '32', status: 'Inprocess', remarks: 'TRANSFORMER REPLACEMENT APPROVED FEB 3. WORK IN PROGRESS.' }
];

function updateFile() {
    try {
        const content = fs.readFileSync(csvPath, 'utf8');
        const lines = content.split('\n');
        const header = lines[0];
        const originalData = [];
        
        // Extract only the 110 complaint rows, ignoring existing summaries/junk
        for (let i = 1; i < lines.length; i++) {
            const line = lines[i].trim();
            if (!line || line.includes('###') || line.includes('STATUS,QTY') || line.includes('TOTAL COMPLAINS')) continue;
            // Match rows starting with a number (SR #)
            if (/^\d+[,"]/.test(line)) {
                originalData.push(line);
                if (originalData.length === 110) break; 
            }
        }

        const verifiedLines = [];
        allCorrections.forEach(corr => {
            const row = originalData.find(r => r.startsWith(corr.sr + ','));
            if (row) {
                const parts = row.split(/,(?=(?:(?:[^"]*"){2})*[^"]*$)/);
                while (parts.length < 43) parts.push('');
                if (corr.status !== 'Duplicate') {
                    parts[11] = corr.status;
                } else {
                    parts[11] = 'Cancel (Duplicate)';
                }
                parts[42] = corr.remarks;
                verifiedLines.push(parts.join(','));
            }
        });

        // Reconstruct file with clean structure
        let newContent = header + '\n' + originalData.join('\n') + '\n\n\n\n### VERIFIED & UPDATED RECORDS ###' + ','.repeat(40) + '\n' + verifiedLines.join('\n') + '\n\n\n\n';

        // Recalculate counts
        const counts = { total: originalData.length, inProgress: 0, quotationPending: 0, approvalWaiting: 0, cancel: 0, completionsPending: 0, invoiceReady: 0, paymentPending: 0, paymentReceived: 0, closed: 0 };
        
        originalData.forEach(row => {
            const parts = row.split(/,(?=(?:(?:[^"]*"){2})*[^"]*$)/);
            if (parts.length > 11) {
                const sr = parts[0].trim().replace(/"/g, '');
                let status = parts[11].trim().toLowerCase();
                
                // Override with corrections for the summary count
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
                else if (status.includes('duplicate')) counts.cancel++; // Count duplicates as cancel for total integrity
            }
        });

        newContent += ',DATE,STATUS,QTY' + ','.repeat(40) + '\n';
        newContent += `,,TOTAL COMPLAINS,${counts.total}\n,,INPROCESS COMPLAINS,${counts.inProgress}\n,,QUOTATION PENDING,${counts.quotationPending}\n,,APPROVAL WAITING,${counts.approvalWaiting}\n,,CANCEL COMPLAINS,${counts.cancel}\n,,COMPLETIONS PENDING,${counts.completionsPending}\n,,INVOICE READY BUT PO PENDING,${counts.invoiceReady}\n,,PAYMENT PENDING,${counts.paymentPending}\n,,PAYMENT RECEIVED,${counts.paymentReceived}\n,,RESOLVED/CLOSED,${counts.closed}\n`;

        fs.writeFileSync(csvPath, newContent);
        console.log('February CSV updated with verified records and clean summary table.');
    } catch (err) {
        console.error('Error updating Feb CSV:', err);
    }
}

updateFile();
