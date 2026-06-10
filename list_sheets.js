const ExcelJS = require('exceljs');

async function listSheets() {
    const workbook = new ExcelJS.Workbook();
    const filePath = 'Customer Complaints & Payment Status 2026 ainy_updated.xlsx';
    
    try {
        await workbook.xlsx.readFile(filePath);
        workbook.worksheets.forEach(sheet => {
            console.log(`Sheet ID: ${sheet.id}, Name: ${sheet.name}`);
        });
    } catch (err) {
        console.error("Error reading excel file:", err);
    }
}

listSheets();
