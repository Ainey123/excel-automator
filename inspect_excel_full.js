const ExcelJS = require('exceljs');

async function inspectFull() {
    const workbook = new ExcelJS.Workbook();
    const filePath = 'Customer Complaints & Payment Status 2026 ainy_updated.xlsx';
    
    try {
        await workbook.xlsx.readFile(filePath);
        const worksheet = workbook.getWorksheet(1); // Assuming the first sheet

        console.log(`Total rows: ${worksheet.rowCount}`);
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

inspectFull();
