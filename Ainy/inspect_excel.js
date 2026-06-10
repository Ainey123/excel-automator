const ExcelJS = require('exceljs');

async function reformatExcel() {
    const workbook = new ExcelJS.Workbook();
    const filePath = 'Customer Complaints & Payment Status 2026 ainy_updated.xlsx';
    console.log(`Reading file: ${filePath}`);
    
    try {
        await workbook.xlsx.readFile(filePath);
        const worksheet = workbook.getWorksheet(1); // Assuming the first sheet

        let summaryRows = [];
        let dataStartIndex = -1;

        // Iterate through rows to find the main header (e.g., 'SR #')
        worksheet.eachRow({ includeEmpty: true }, (row, rowNumber) => {
            const firstCellVal = row.getCell(1).value;
            const secondCellVal = row.getCell(2).value;
            
            if (dataStartIndex === -1) {
                // If we haven't found the main header yet
                if (typeof firstCellVal === 'string' && (firstCellVal.trim() === 'SR #' || firstCellVal.trim() === 'SR#')) {
                    dataStartIndex = rowNumber;
                } else if (typeof secondCellVal === 'string' && secondCellVal.trim() === 'DATE') {
                    // Sometimes SR # is empty or shifted
                    dataStartIndex = rowNumber;
                }
            }
        });

        console.log(`Found data start at row: ${dataStartIndex}`);
        
        if (dataStartIndex === -1 || dataStartIndex === 1) {
            console.log("No summary found at the top or data already starts at row 1. Checking if summary is elsewhere.");
            // We might just need to read it and print the first 20 rows to understand the structure
            for (let i = 1; i <= Math.min(20, worksheet.rowCount); i++) {
                 let rowVals = [];
                 worksheet.getRow(i).eachCell({ includeEmpty: true }, (cell) => {
                     rowVals.push(cell.value);
                 });
                 console.log(`Row ${i}:`, rowVals.slice(0, 10)); // print first 10 columns
            }
            return;
        }

        console.log(`Summary is in rows 1 to ${dataStartIndex - 1}`);
        // Now I will just print the top rows to see what they look like, then in the next step I will write the actual reformatter
        for (let i = 1; i <= dataStartIndex; i++) {
             let rowVals = [];
             worksheet.getRow(i).eachCell({ includeEmpty: true }, (cell) => {
                 rowVals.push(cell.value);
             });
             console.log(`Row ${i}:`, rowVals.slice(0, 10)); // print first 10 columns
        }
        
    } catch (err) {
        console.error("Error reading excel file:", err);
    }
}

reformatExcel();
