# Power BI Dashboard Guide

A `.pbix` file can only be created inside Power BI Desktop (Windows), so this guide
walks you through building the dashboard from the cleaned data in about 30-45 minutes.
When finished, save it as `powerbi/Sales_Dashboard.pbix` and add a screenshot to
`powerbi/screenshots/` so the repo shows your work.

## 1. Load the data
1. Open **Power BI Desktop** > **Home > Get data > Text/CSV**.
2. Select `data/processed/sales_clean.csv` > **Transform Data**.
3. In Power Query confirm types: `order_date` = Date, `sales`/`profit` = Fixed decimal number,
   `quantity` = Whole number, `discount` = Percentage, text columns = Text.
4. Rename the query to **Sales** and click **Close & Apply**.

## 2. Build the data model
1. **Modeling > New table** and paste the `Calendar` table from `dax_measures.dax`.
2. In **Model view**, drag `Calendar[Date]` onto `Sales[order_date]` (one-to-many).
3. Select the Calendar table > **Table tools > Mark as date table** using `Date`.
4. Sort `Calendar[Month]` by `Calendar[Month No]`.

## 3. Add the DAX measures
Paste each measure from `dax_measures.dax` using **Modeling > New measure**.
Set formats: Sales/Profit/AOV as currency, margin and YoY as percentage.

## 4. Dashboard layout

**Page 1 - Executive Overview**

| Area | Visual | Fields |
|---|---|---|
| Top row | 5 **Card** visuals | Total Sales, Total Profit, Profit Margin %, Total Orders, Avg Order Value |
| Left middle | **Line chart** | X: Calendar[Month] / Year, Y: Total Sales and Total Profit |
| Right middle | **Filled map** or **Bar chart** | Location/Axis: region, Values: Total Sales |
| Bottom left | **Donut chart** | Legend: category, Values: Total Sales |
| Bottom right | **Clustered bar** | Axis: product, Values: Total Sales (Top N = 10) |
| Left side | **Slicers** | Year, Region, Category, Segment |

**Page 2 - Product & Profit Analysis**
- Matrix: product x region with Total Sales and Profit Margin %, with conditional formatting.
- Scatter chart: X = Total Sales, Y = Profit Margin %, Details = product, Size = Units Sold.
- Column chart: Profit Margin % by `discount`, which shows the effect of heavy discounting.
- Table: Loss-making Orders by product.

**Page 3 - Customer Analysis**
- Cards: Total Customers, Repeat Customer %.
- Bar: Top 10 customers by Total Sales (Top N filter on `customer_id`).
- Column chart: Total Sales by `segment`.
- Line: Sales YoY % by Quarter.

## 5. Formatting tips
- Use one colour theme (View > Themes) and consistent fonts.
- Add a title text box and place slicers in a left-hand panel.
- Turn on **Sync slicers** (View > Sync slicers) so filters apply across pages.
- Add **Drill-through** from Region to a detail page, and tooltips for context.
- Add **Bookmarks** or page navigation buttons for a polished feel.

## 6. Publish and share
- **Home > Publish** to the Power BI Service (free work/school account needed).
- Export screenshots (File > Export > PDF) and save them to `powerbi/screenshots/`.
