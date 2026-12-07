# DEQA SHOP
### Simple Clothing Shop Point of Sale & Inventory Management System

Deqa Shop is a lightweight, modern Point of Sale (POS) and inventory management application designed for clothing retailers.

It helps shop owners manage clothing products, track stock by size and colour, record sales, monitor cash and M-Pesa payments, and reconcile cashier shifts.

The system is intentionally designed to be simple, practical and easy to operate without the complexity of a full ERP.

---

## 1. Core Features

### Product Management
- Register products with product name and company/brand.
- Add product photographs.
- Set buying and selling prices.
- Manage clothing sizes and colours.
- Track stock separately for each size and colour combination.
- Keep products saved even when stock reaches zero.
- Edit existing product information.
- Search products by name, brand, size or colour.

### Inventory Management
- Record initial stock quantities.
- Add stock to existing products without recreating them.
- Maintain stock addition history.
- Track previous and current stock quantities.
- Receive low-stock warnings.
- Monitor available stock by product variation.
- Maintain stock movement records.

### Point of Sale
- Simple and fast sales interface.
- Search and select products.
- Select size and colour.
- Specify quantities.
- Apply discounts to individual items or entire sales.
- Record optional customer names and phone numbers.
- Generate and print sales receipts.

### Payment Management
Deqa Shop supports three payment arrangements:

| Payment method | Description |
|---|---|
| Cash | Record physical cash payments. |
| M-Pesa | Record M-Pesa payments. |
| Split payment | Accept a combination of cash and M-Pesa for one sale. |

Cash and M-Pesa collections are tracked separately for accurate reporting.

M-Pesa payment recording and automated Safaricom Daraja integration are separate capabilities. Automated payment verification should only be considered implemented when the integration is operational.

### Shift Management
- Open cashier shifts.
- Record opening cash balances.
- Associate sales with active shifts.
- Record closing cash balances.
- Calculate expected closing cash.
- Identify cash shortages and surpluses.
- Keep M-Pesa collections separate from physical cash.
- Maintain historical shift records.
- Record operators responsible for opening and closing shifts.

### Dashboard and Reports
- Daily sales totals.
- Cash collections.
- M-Pesa collections.
- Transaction history.
- Estimated gross profit.
- Current stock quantities.
- Stock valuation.
- Low-stock products.
- Sales filtering by date or date range.
- Stock addition history.
- Export product and sales records.

---

## 2. User Roles and Permissions

The system supports two primary user roles.

### Administrator

Administrators have full system access.

They can:
- Create and edit products.
- Add and adjust stock.
- Manage product variations.
- Change buying and selling prices.
- View all sales.
- Review stock movement history.
- View all cashier shifts.
- Review cash reconciliation.
- View reports.
- Export records.
- Manage user accounts.

### Sales Operator

Sales operators have access to day-to-day shop operations.

They can:
- Log in.
- Open and close their shifts.
- Record sales.
- Receive cash and M-Pesa payments.
- Apply discounts.
- Generate and print receipts.
- View permitted sales and shift information.

**Important:** Only administrators can modify product information or add and adjust stock. All sales operators are permitted to apply discounts.

Sensitive permissions must be enforced by the backend, not merely hidden in the user interface.

---

## 3. Product and Stock Structure

Products are registered once and retained in the catalogue.

Stock is tracked independently by size and colour.

Example:

| Product | Brand | Colour | Size | Quantity |
|---|---|---|---|---:|
| Casual Shirt | Brand A | Blue | M | 5 |
| Casual Shirt | Brand A | Blue | L | 8 |
| Casual Shirt | Brand A | Black | M | 4 |
| Casual Shirt | Brand A | Black | L | 0 |

When new stock arrives, the administrator adds the quantity to the existing variation.

Products must never disappear from the catalogue simply because their stock reaches zero.

---

## 4. Shift Reconciliation

Each cashier shift starts with an opening cash balance.

Expected closing cash is calculated as:

**Expected Closing Cash = Opening Cash + Cash Sales - Cash Refunds Paid in Cash**

The system compares expected cash against the actual physical cash counted.

Any shortage or surplus must be recorded, with an explanation for discrepancies.

M-Pesa collections are excluded from physical cash reconciliation.

Completed shifts remain available for historical review.

---

## 5. Technology and Architecture

The repository's existing technology stack and architecture should be maintained unless a documented technical reason requires a change.

The existing project has used:

- **Backend:** Python, Django and Django REST Framework.
- **Frontend:** Angular.
- **Database:** PostgreSQL / Neon.
- **Database connectivity:** Django database configuration using `dj-database-url` and PostgreSQL driver.
- **Deployment:** Vercel-compatible frontend/backend configuration, subject to the actual deployment architecture.

Refer to the current source code and configuration files for the authoritative implementation details.

---

## 6. Currency and Regional Configuration

The application is configured for Kenyan retail operations.

- Currency: Kenyan Shillings (KES).
- Display format: KSh.
- Time zone: Africa/Nairobi.
- Payment methods: Cash and M-Pesa.
- Prices and financial records must use appropriate decimal precision.

Example:

`KSh 1,500.00`

---

## 7. Security and Data Integrity

The system must:
- Require authenticated access.
- Enforce administrator and operator permissions.
- Maintain stock movement history.
- Maintain sales and payment records.
- Prevent unauthorised stock changes.
- Prevent negative inventory unless explicitly authorised.
- Preserve completed shift records.
- Maintain an audit trail of important operations.
- Protect database credentials and API secrets.
- Avoid exposing sensitive configuration in frontend code or version control.

---

## 8. Installation and Development

Installation instructions must reflect the actual dependencies and configuration in the repository.

Typical development setup:

1. Clone the repository.
2. Configure backend environment variables.
3. Install backend dependencies.
4. Configure the PostgreSQL database.
5. Run database migrations.
6. Install frontend dependencies.
7. Start the backend and frontend development servers.

Consult the backend and frontend project configuration for the exact commands.

Do not use obsolete MySQL setup instructions if the current application is configured for PostgreSQL.

---

## 9. Project Design Principles

Deqa Shop follows five central principles:

1. **Simplicity:** Essential shop operations should require minimal steps.
2. **Accuracy:** Stock, sales and payments must reconcile correctly.
3. **Accountability:** Every important operation must be attributable to a user.
4. **Security:** Only authorised administrators can modify products and stock.
5. **Usability:** The application should work comfortably on desktop computers, tablets and mobile devices.

The objective is not to build a complicated business management platform. It is to provide a dependable clothing-shop POS that makes everyday retail operations easier.

---

## 10. Project Status

This README describes the intended product scope and requirements. Individual features should only be marked complete after they have been implemented and verified in the application.

**Project:** Deqa Shop
**Category:** Clothing Retail POS & Inventory Management
**Primary Currency:** Kenyan Shillings (KES)
**Primary Payment Methods:** Cash and M-Pesa
**Target Users:** Clothing shop owners, administrators and sales operators.

---

## Development Setup

### Backend

```bash
cd backend
python3 -m pip install -r requirements.txt
cp .env.example .env
python3 manage.py migrate
python3 manage.py runserver
```

Set `DATABASE_URL` to a PostgreSQL connection string for PostgreSQL or Neon. When
`DATABASE_URL` is omitted, Django uses a local SQLite database for development.

### Frontend

```bash
cd frontend/deqa-shop
npm install
npm start
```

The Angular development server proxies `/api` requests to Django at
`http://127.0.0.1:8000`.