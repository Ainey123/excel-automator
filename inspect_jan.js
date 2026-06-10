const ExcelJS = require('exceljs');

async function inspectJan() {
    const workbook = new ExcelJS.Workbook();
    const filePath = 'Customer Complaints & Payment Status 2026 ainy_updated.xlsx';
    
    try {
        await workbook.xlsx.readFile(filePath);
        const worksheet = workbook.getWorksheet('Jan 2026');

        console.log(`Total rows in Jan 2026: ${worksheet.rowCount}`);
        for (let i = 1; i <= Math.min(50, worksheet.rowCount); i++) {
            let rowVals = [];
            worksheet.getRow(i).eachCell({ includeEmpty: true }, (cell) => {
                rowVals.push(cell.value);
            });
            console.log(`Row ${i}:`, rowVals.slice(0, 10));
        }
    } catch (err) {
        console.error("Error reading excel file:", err);
    }
}

inspectJan();
