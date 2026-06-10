const ExcelJS = require('exceljs');

async function formatSheet() {
    const filePath = 'Customer Complaints & Payment Status 2026 ainy_updated.xlsx';
    const outputPath = 'Customer Complaints & Payment Status 2026 ainy_formatted.xlsx';
    const workbook = new ExcelJS.Workbook();
    
    console.log("Reading workbook...");
    await workbook.xlsx.readFile(filePath);
    
    const sheetName = 'Jan 2026';
    const ws = workbook.getWorksheet(sheetName);
    
    if (!ws) {
        console.error(`Sheet ${sheetName} not found!`);
        return;
    }

    console.log("Extracting summary table...");
    // The summary is in rows 1 to 14. 
    // The main data header is on row 15.
    
    const summaryRows = [];
    for (let i = 1; i <= 14; i++) {
        const row = ws.getRow(i);
        const rowData = [];
        row.eachCell({ includeEmpty: true }, (cell, colNumber) => {
            rowData[colNumber] = {
                value: cell.value,
                style: cell.style
            };
        });
        summaryRows.push(rowData);
    }
    
    console.log("Removing top 14 rows...");
    ws.spliceRows(1, 14); // This deletes rows 1-14 and shifts the rest up. So row 15 becomes row 1.
    
    console.log("Appending summary table to the bottom...");
    // Find the new last row
    const lastRow = ws.rowCount;
    
    // Add a couple of blank rows for spacing
    ws.addRow([]);
    ws.addRow([]);
    
    const summaryStartRow = ws.rowCount + 1;
    
    for (let i = 0; i < summaryRows.length; i++) {
        const rowData = summaryRows[i];
        const newRow = ws.addRow([]);
        
        if (rowData) {
            rowData.forEach((cellData, colNumber) => {
                if (cellData) {
                    const cell = newRow.getCell(colNumber);
                    cell.value = cellData.value;
                    // Copy font and basic styling, but maybe not the exact style object to avoid conflicts
                    if (cellData.style) {
                         cell.style = Object.assign({}, cellData.style);
                    }
                }
            });
        }
    }

    console.log("Applying professional formatting...");
    // Format the main header (now row 1)
    const headerRow = ws.getRow(1);
    headerRow.font = { name: 'Calibri', size: 12, bold: true, color: { argb: 'FFFFFFFF' } };
    headerRow.fill = {
        type: 'pattern',
        pattern: 'solid',
        fgColor: { argb: 'FF004B87' } // Professional dark blue
    };
    headerRow.alignment = { vertical: 'middle', horizontal: 'center', wrapText: true };
    
    // Set a default row height for header
    headerRow.height = 30;

    // Apply borders to the main data and auto-adjust column widths
    const maxCol = ws.columnCount;
    for (let i = 1; i <= maxCol; i++) {
        const col = ws.getColumn(i);
        let maxLength = 10;
        
        col.eachCell({ includeEmpty: true }, (cell, rowNumber) => {
            // Apply borders to main data cells (up to the empty rows before summary)
            if (rowNumber <= lastRow) {
                cell.border = {
                    top: {style:'thin', color: {argb:'FFCCCCCC'}},
                    left: {style:'thin', color: {argb:'FFCCCCCC'}},
                    bottom: {style:'thin', color: {argb:'FFCCCCCC'}},
                    right: {style:'thin', color: {argb:'FFCCCCCC'}}
                };
            }
            
            // Calculate column width
            if (cell.value) {
                const valStr = cell.value.toString();
                if (valStr.length > maxLength) {
                    maxLength = valStr.length;
                }
            }
        });
        
        // Cap width to max 40 so it doesn't get too crazy for long text
        col.width = Math.min(maxLength + 2, 40);
    }
    
    // Format the summary table at the bottom
    const summaryHeaderRow = ws.getRow(summaryStartRow);
    summaryHeaderRow.font = { name: 'Calibri', size: 12, bold: true, color: { argb: 'FFFFFFFF' } };
    summaryHeaderRow.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FF4F81BD' } };
    
    // Make the total numbers bold
    for (let i = summaryStartRow + 1; i < summaryStartRow + summaryRows.length; i++) {
        const row = ws.getRow(i);
        row.font = { name: 'Calibri', size: 11, bold: true };
    }

    console.log("Saving new workbook...");
    await workbook.xlsx.writeFile(outputPath);
    console.log("Done!");
}

formatSheet().catch(console.error);
