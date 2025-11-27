# Local Artisan Marketplace

## Project Overview
A Django-based e-commerce platform connecting local artisans with buyers. The platform supports inventory, order, and delivery management, provides a browsable storefront, and exposes a full-featured REST API (DRF) with PostgreSQL/PostGIS and Redis integrations. Designed for transactional safety and spatial logic for local deliveries. 

## Data Model & Core Entities

- **VendorProfile**: Artisan store profile connected to a user. Includes store name, contact info, image, description, and a spatial `delivery_area` (Polygon, PostGIS).
- **ProductCategory**: Multi-tree product categorization for complex filtering.
- **Product**: Item for sale. Tied to vendor and category. Includes image, price, stock tracking, activity status, timestamps.
- **Customer**: User with extended profile, address, and spatial point location.
- **Order**: Tracks vendor, customer, status (pending/accepted/completed), total, and timestamps.
- **OrderItem**: Items within an order, linking product, quantity, and unit price.
- **Delivery**: One-to-one with Order. Includes method (pickup/local), address, point, eligibility, and completion date.

## Key Features
- **Vendor Profile Management**: CRUD via DRF ViewSets. Full API and profile image support.
- **Product Catalog**: Multi-level categories, vendor and product API endpoints.
- **Customer Order Workflow**: Cart-style order creation, vendor-side acceptance, and itemized order lines, with transactional atomicity guaranteed.
- **Inventory & Stock**: Real-time decrement and reservation using Redis (for cache) and row-level locks at order time, preventing overselling.
- **Delivery Coordination**: Vendors draw delivery area (polygon). Order API and view validates if customer address (`Point`) is within delivery area (`Polygon`; PostGIS).
- **Sales Reporting**: /vendors/:id/sales-report endpoint gives daily or monthly window aggregation using SQL window functions.
- **Storefront HTML**: Ready for Django template views; structure supports dynamic DRF-powered storefronts.

## API Overview
- `/api/vendors/` CRUD and delivery window reporting/eligibility endpoints
- `/api/products/` CRUD
- `/api/categories/` CRUD
- `/api/orders/` CRUD (cart/checkout)
- `/api/customers/` CRUD
- `/api/deliveries/` CRUD
- `/api/vendors/:id/delivery-eligibility/` (POST: {location})
- `/api/vendors/:id/sales-report/` (GET: ?window=day|month)
- `/api-token-auth/` Standard DRF token obtaining endpoint

## Security
- Endpoints default to Token and Session authentication.
- Orders and vendor actions require authentication.

## Layered Architecture & Design
- **Domain Models**: Pure data model layer (Django ORM, with GIS for geometry).
- **Service Layer**: All logic, business rules, and data access patterns are implemented as service functions (app/services.py). Transactions, row locking, atomic order/stock/decrement handled safely.
- **API Layer**: DRF Serializers for all models. DRF ViewSets for domain objects. Routers organized in resource-first style. Extra endpoints provided for eligibility/reporting.
- **Repository Pattern**: Service layer mediates all business/data access logic.

## Extensibility
- Designed for easy introduction of additional delivery options, payment methods, vendor groups, or richer reporting/dashboard endpoints.
- Full spatial (GIS) support and optimized queries for reporting and order eligibility.

## Testing
- Model, service, and API tests ensure integrity and correct transactional behavior.

## Running & Setup
- Clone repo; see `Makefile` for all commands.
- `make setup` to setup DB, apply migrations, and install requirements.
- `.env` defines DB, Redis, and Django config.

## Development & Production
- Optimized for PostgreSQL/PostGIS and Redis caching.
- All settings configured for separation of environment, strong logging, and default development convenience.

## Contact
- For questions or support, see project maintainers or repository issues.
