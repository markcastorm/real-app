# Archived Files

This folder contains files that were moved from the main server directory during code cleanup.

## Archived on: August 17, 2025

## Files Archived:

### Old Flask Applications
- `app.py` - Original Flask app
- `real_estate_app.py` - Alternative Flask app that was causing port conflicts

### Old Model Definitions  
- `models.py` - Old model definitions
- `models_real_estate.py` - Old model definitions with incorrect schema

### Old Controllers
- `property_controllers.py` - Old property management functions
- `application_controllers.py` - Old application management functions  
- `tenant_manager_controllers.py` - Old tenant/manager management functions

### Test and Sample Files
- `test_endpoints.py` - Old endpoint testing script
- `create_sample_data.py` - Old sample data generation script
- `seed.py` - Old database seeding script

### Frontend Files (Misplaced)
- `src/` - TypeScript source files (belongs in client folder)
- `tsconfig.json` - TypeScript configuration
- `package.json` - Node.js package file (belongs in client folder)
- `package-lock.json` - Node.js lock file (belongs in client folder)

### Database Related
- `prisma/` - Prisma ORM files (replaced with SQLAlchemy)

### Static Assets
- `staticuploadsproperties/` - Old static file storage
- `dist/` - Old build output

## Current Clean Architecture

The main server now uses:
- `app_clean.py` - Clean Flask application
- `controllers/` - Modular controller classes
- `models/` - Clean SQLAlchemy model definitions
- `services/` - Business logic services
- `utils/` - Utility functions

## Notes

These files were archived rather than deleted to preserve project history and allow for reference if needed. The current clean architecture resolves the import conflicts and schema mismatches that were present in the archived code.