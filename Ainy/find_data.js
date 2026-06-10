const ExcelJS = require('exceljs');

async function findData() {
    const workbook = new ExcelJS.Workbook();
    const filePath = 'Customer Complaints & Payment Status 2026 ainy_updated.xlsx';
    
    try {
        await workbook.xlsx.readFile(filePath);
        const worksheet = workbook.getWorksheet(1);

        worksheet.eachRow({ includeEmpty: false }, (row, rowNumber) => {
            let rowVals = [];
            row.eachCell({ includeEmpty: true }, (cell) => {
                rowVals.push(cell.value);
            });
            const rowStr = rowVals.join(' ').toLowerCase();
            if (rowStr.includes('date') || rowStr.includes('sr #') || rowStr.includes('status') || rowVals.some(v => v !== null)) {
                 // Print any non-empty row just to see what's inside
                 if (rowVals.filter(v => v !== null).length > 0) {
                     console.log(`Row ${rowNumber}:`, rowVals.slice(0, 15));
                 }
            }
        });
        
    } catch (err) {
        console.error("Error reading excel file:", err);
    }
}

findData();
