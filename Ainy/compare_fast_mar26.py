import pandas as pd
import sys

try:
    # Read the master complaints/payment status file
    df_master = pd.read_excel('Customer_Complaints___Payment_Status_2026_ainy_updated_6.xlsx', sheet_name=None)
    
    master_invoices = set()
    for sheet_name, df in df_master.items():
        # Look for Invoice No columns
        inv_cols = [c for c in df.columns if 'invoice' in str(c).lower() or 'inv #' in str(c).lower() or 'inv#' in str(c).lower()]
        for col in inv_cols:
            for val in df[col].dropna():
                val_str = str(val).strip()
                if val_str:
                    master_invoices.add(val_str)
                
    print(f"Total unique invoices in master: {len(master_invoices)}")
    
    # Read the FAST ENGINEERING MAR - 26 (3) file
    # The header is on the second row (index 1)
    df_fast = pd.read_excel('FAST ENGINEERING MAR - 26 (3).xlsb', engine='pyxlsb', sheet_name='PAYMENT DETAILS TILL MAR - 26', header=1)
    
    missing_invoices = []
    
    # Look for Invoice No columns
    inv_cols = [c for c in df_fast.columns if 'invoice' in str(c).lower() or 'inv' in str(c).lower()]
    if not inv_cols:
        print("No invoice column found in Fast sheet. Columns are:", df_fast.columns)
    else:
        print(f"Invoice columns in Fast sheet: {inv_cols}")
        for col in inv_cols:
            if 'amount' in col.lower():
                continue # skip "Sum of Invoice Amount"
            for val in df_fast[col].dropna():
                val_str = str(val).strip()
                if val_str and val_str not in master_invoices:
                    missing_invoices.append(val_str)
                    
    print(f"Total missing invoices: {len(missing_invoices)}")
    
    # Write to CSV
    missing_df = pd.DataFrame({'Missing_Invoice_No': list(set(missing_invoices))})
    missing_df.to_csv('Missing_Fast_Engineering_Mar_26.csv', index=False)
    print("Saved to Missing_Fast_Engineering_Mar_26.csv")
    
except Exception as e:
    print("Error:", e)
    import traceback
    traceback.print_exc()
