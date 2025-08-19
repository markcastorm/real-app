from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import and_, or_
import json
from datetime import datetime
from models.database import db
from models.property import Property, Location, PropertyType
from models.manager import Manager
from models import Tenant
from models.application import Application
from services.prisma_bridge_service import PrismaBridgeService


class PropertyController:
    
    @staticmethod
    def get_properties():
        """Get properties with optional filtering and search"""
        try:
            # Get query parameters
            search = request.args.get('search', '')
            min_price = request.args.get('minPrice', type=float)
            max_price = request.args.get('maxPrice', type=float)
            bedrooms = request.args.get('bedrooms', type=int)
            bathrooms = request.args.get('bathrooms', type=float)
            property_type = request.args.get('propertyType')
            location = request.args.get('location', '')
            page = request.args.get('page', 1, type=int)
            per_page = min(request.args.get('per_page', 20, type=int), 100)
            
            # Build query
            query = Property.query.join(Location)
            
            # Apply search filter
            if search:
                search_term = f"%{search}%"
                query = query.filter(
                    or_(
                        Property.name.ilike(search_term),  # Use DB field name
                        Property.description.ilike(search_term),
                        Location.city.ilike(search_term),
                        Location.state.ilike(search_term),
                        Location.address.ilike(search_term)
                    )
                )
            
            # Apply location filter
            if location:
                location_term = f"%{location}%"
                query = query.filter(
                    or_(
                        Location.city.ilike(location_term),
                        Location.state.ilike(location_term),
                        Location.address.ilike(location_term)
                    )
                )
            
            # Apply price filters
            if min_price is not None:
                query = query.filter(Property.price_per_month >= min_price)  # Use DB field name
            if max_price is not None:
                query = query.filter(Property.price_per_month <= max_price)  # Use DB field name
            
            # Apply bedroom/bathroom filters
            if bedrooms is not None:
                query = query.filter(Property.beds >= bedrooms)  # Use DB field name
            if bathrooms is not None:
                query = query.filter(Property.baths >= bathrooms)  # Use DB field name
            
            # Apply property type filter
            if property_type and property_type != 'any':
                query = query.filter(Property.property_type == property_type)
            
            # Order by posted date (newest first)
            query = query.order_by(Property.posted_date.desc())
            
            # Paginate
            properties = query.paginate(
                page=page,
                per_page=per_page,
                error_out=False
            )
            
            return jsonify({
                'properties': [prop.to_dict() for prop in properties.items],
                'total': properties.total,
                'pages': properties.pages,
                'current_page': page,
                'per_page': per_page,
                'has_next': properties.has_next,
                'has_prev': properties.has_prev
            }), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching properties: {str(e)}"}), 500
    
    @staticmethod
    def get_property_by_id(property_id):
        """Get a single property by ID"""
        try:
            property = Property.query.get(property_id)
            if not property:
                return jsonify({"message": "Property not found"}), 404
            
            return jsonify(property.to_dict()), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching property: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def create_property():
        """Create a new property (Manager only)"""
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            # Validate required fields
            required_fields = ['title', 'description', 'rent_amount', 'bedrooms', 'bathrooms', 'square_feet', 'property_type', 'location']
            for field in required_fields:
                if field not in data:
                    return jsonify({"message": f"Missing required field: {field}"}), 400
            
            # Get manager cognito_id using bridge service
            manager_cognito_id = PrismaBridgeService.get_manager_cognito_id(current_user_id)
            if not manager_cognito_id:
                return jsonify({"message": "Manager not found or invalid"}), 403
            
            # Create or find location
            location_data = data['location']
            location = Location.query.filter_by(
                address=location_data['address'],
                city=location_data['city'],
                state=location_data['state']
            ).first()
            
            if not location:
                # Build coordinates string for PostGIS if lat/lng provided
                coordinates = None
                if location_data.get('latitude') and location_data.get('longitude'):
                    coordinates = f"POINT({location_data['longitude']} {location_data['latitude']})"
                
                location = Location(
                    address=location_data['address'],
                    city=location_data['city'],
                    state=location_data['state'],
                    country=location_data.get('country', 'USA'),
                    postal_code=location_data.get('zip_code', location_data.get('postal_code', '')),
                    coordinates=coordinates
                )
                db.session.add(location)
                db.session.flush()
            
            # Create property using Prisma schema
            property = Property(
                name=data['title'],
                description=data['description'],
                price_per_month=data['rent_amount'],
                security_deposit=data.get('security_deposit', data['rent_amount']),  # Default to 1 month rent
                application_fee=data.get('application_fee', 50.0),  # Default application fee
                beds=data['bedrooms'],
                baths=data['bathrooms'],
                square_feet=data['square_feet'],
                property_type=PropertyType(data['property_type']),
                is_parking_included=data.get('parking_available', False),
                is_pets_allowed=data.get('pets_allowed', False),
                photo_urls=str(data.get('images', [])),  # Store as string representation
                amenities=str(data.get('amenities', [])),
                highlights=str(data.get('highlights', [])),
                location_id=location.id,
                manager_cognito_id=manager_cognito_id  # Use cognito_id instead of user_id
            )
            
            db.session.add(property)
            db.session.commit()
            
            return jsonify({
                "message": "Property created successfully",
                "property": property.to_dict()
            }), 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error creating property: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_manager_properties():
        """Get properties for the current manager"""
        try:
            import sqlite3
            import os
            current_user_id = get_jwt_identity()
            print(f"DEBUG: get_manager_properties called for user_id: {current_user_id}")
            
            # Direct database query to bypass model issues
            db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'real_estate.db')
            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = """
            SELECT 
                p.id, p.name, p.description, p.propertyType as property_type,
                p.beds, p.baths, p.squareFeet as square_feet,
                p.pricePerMonth as price_per_month, p.securityDeposit as security_deposit,
                p.applicationFee as application_fee, p.isParkingIncluded as is_parking_included,
                p.isPetsAllowed as is_pets_allowed, p.photoUrls as photo_urls,
                p.amenities, p.highlights, p.averageRating as average_rating,
                p.numberOfReviews as number_of_reviews,
                l.address, l.city, l.state, l.postalCode as postal_code, l.country
            FROM Property p
            JOIN Location l ON p.locationId = l.id
            WHERE p.manager_id = ?
            ORDER BY p.postedDate DESC
            """
            
            cursor.execute(query, (current_user_id,))
            rows = cursor.fetchall()
            
            properties = []
            for row in rows:
                photo_urls = json.loads(row['photo_urls']) if row['photo_urls'] else []
                amenities = json.loads(row['amenities']) if row['amenities'] else []
                highlights = json.loads(row['highlights']) if row['highlights'] else []
                print(f"DEBUG: photo_urls parsed: {photo_urls}, type: {type(photo_urls)}")
                
                prop = {
                    'id': row['id'],
                    'name': row['name'],
                    'title': row['name'],
                    'description': row['description'], 
                    'property_type': row['property_type'],
                    'beds': row['beds'],
                    'bedrooms': row['beds'],
                    'baths': float(row['baths']) if row['baths'] else 0,
                    'bathrooms': float(row['baths']) if row['baths'] else 0,
                    'square_feet': row['square_feet'],
                    'price_per_month': float(row['price_per_month']) if row['price_per_month'] else 0,
                    'pricePerMonth': float(row['price_per_month']) if row['price_per_month'] else 0,
                    'photoUrls': photo_urls,  # Already parsed as array
                    'photo_urls': photo_urls, # Both formats for compatibility
                    'amenities': amenities,   # Already parsed as array
                    'highlights': highlights, # Already parsed as array
                    'average_rating': float(row['average_rating']) if row['average_rating'] else 0,
                    'averageRating': float(row['average_rating']) if row['average_rating'] else 0,
                    'number_of_reviews': int(row['number_of_reviews']) if row['number_of_reviews'] else 0,
                    'numberOfReviews': int(row['number_of_reviews']) if row['number_of_reviews'] else 0,
                    'location': {
                        'address': row['address'],
                        'city': row['city'],
                        'state': row['state'],
                        'postal_code': row['postal_code'],
                        'country': row['country']
                    }
                }
                properties.append(prop)
            
            conn.close()
            return jsonify(properties), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching manager properties: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_tenant_favorites():
        """Get favorite properties for the current tenant"""
        try:
            current_user_id = get_jwt_identity()
            
            # Get the tenant record for the current user
            from models import Tenant
            from models.favorite import Favorite
            
            tenant = Tenant.query.filter_by(user_id=current_user_id).first()
            if not tenant:
                return jsonify({"message": "Tenant profile not found"}), 404
            
            # Get favorites with property details
            favorites = Favorite.query.filter_by(tenant_id=tenant.id)\
                .join(Property)\
                .order_by(Favorite.created_at.desc()).all()
            
            return jsonify([fav.to_dict() for fav in favorites]), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching favorites: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def toggle_favorite():
        """Toggle favorite status for a property"""
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            property_id = data.get('property_id')
            
            if not property_id:
                return jsonify({"message": "property_id is required"}), 400
            
            # Get the tenant record for the current user
            from models import Tenant
            from models.favorite import Favorite
            
            tenant = Tenant.query.filter_by(user_id=current_user_id).first()
            if not tenant:
                return jsonify({"message": "Tenant profile not found"}), 404
            
            # Check if property exists
            property = Property.query.get(property_id)
            if not property:
                return jsonify({"message": "Property not found"}), 404
            
            # Check if favorite already exists
            existing_favorite = Favorite.query.filter_by(
                tenant_id=tenant.id,
                property_id=property_id
            ).first()
            
            if existing_favorite:
                # Remove favorite
                db.session.delete(existing_favorite)
                db.session.commit()
                is_favorite = False
                message = "Property removed from favorites"
            else:
                # Add favorite
                new_favorite = Favorite(
                    tenant_id=tenant.id,
                    property_id=property_id
                )
                db.session.add(new_favorite)
                db.session.commit()
                is_favorite = True
                message = "Property added to favorites"
            
            return jsonify({
                "message": message,
                "is_favorite": is_favorite
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error toggling favorite: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def update_property(property_id):
        """Update a property (Manager only)"""
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            # Get property and verify ownership
            property = Property.query.filter_by(id=property_id, manager_id=current_user_id).first()
            if not property:
                return jsonify({"message": "Property not found or access denied"}), 404
            
            # Update basic property fields
            updatable_fields = [
                'title', 'description', 'rent_amount', 'security_deposit',
                'bedrooms', 'bathrooms', 'square_feet', 'property_type',
                'furnished', 'parking_available', 'pets_allowed', 'smoking_allowed',
                'lease_term_months', 'availability_status', 'amenities'
            ]
            
            for field in updatable_fields:
                if field in data:
                    if field == 'property_type':
                        try:
                            from models.property import PropertyType
                            property.property_type = PropertyType(data[field])
                        except ValueError:
                            return jsonify({"message": f"Invalid property type: {data[field]}"}), 400
                    elif field == 'availability_status':
                        try:
                            from models.property import AvailabilityStatus
                            property.availability_status = AvailabilityStatus(data[field])
                        except ValueError:
                            return jsonify({"message": f"Invalid availability status: {data[field]}"}), 400
                    else:
                        setattr(property, field, data[field])
            
            # Update location if provided
            if 'location' in data:
                location_data = data['location']
                location = property.location
                
                location_fields = ['address', 'city', 'state', 'zip_code', 'country', 'neighborhood']
                for field in location_fields:
                    if field in location_data:
                        setattr(location, field, location_data[field])
                
                # Update coordinates if provided
                if 'latitude' in location_data and 'longitude' in location_data:
                    location.latitude = location_data['latitude']
                    location.longitude = location_data['longitude']
            
            # property.updated_at = datetime.utcnow()  # Field doesn't exist in DB
            db.session.commit()
            
            return jsonify({
                "message": "Property updated successfully",
                "property": property.to_dict()
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error updating property: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def delete_property(property_id):
        """Delete a property (Manager only)"""
        try:
            current_user_id = get_jwt_identity()
            
            # Get property and verify ownership
            property = Property.query.filter_by(id=property_id, manager_id=current_user_id).first()
            if not property:
                return jsonify({"message": "Property not found or access denied"}), 404
            
            # Check if property has active leases
            from models.lease import Lease, LeaseStatus
            active_leases = Lease.query.filter_by(
                property_id=property_id,
                status=LeaseStatus.ACTIVE
            ).count()
            
            if active_leases > 0:
                return jsonify({
                    "message": "Cannot delete property with active leases. Please terminate all leases first."
                }), 400
            
            # Check if property has pending applications
            from models.application import Application, ApplicationStatus
            pending_applications = Application.query.filter_by(
                property_id=property_id,
                status=ApplicationStatus.PENDING
            ).count()
            
            if pending_applications > 0:
                return jsonify({
                    "message": "Cannot delete property with pending applications. Please resolve all applications first."
                }), 400
            
            # Store property title for response
            property_title = property.title
            
            # Delete the property (this will cascade to related records)
            db.session.delete(property)
            db.session.commit()
            
            return jsonify({
                "message": f"Property '{property_title}' deleted successfully"
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error deleting property: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_property_analytics(property_id):
        """Get analytics for a specific property (Manager only)"""
        try:
            current_user_id = get_jwt_identity()
            
            # Get property and verify ownership
            property = Property.query.filter_by(id=property_id, manager_id=current_user_id).first()
            if not property:
                return jsonify({"message": "Property not found or access denied"}), 404
            
            from models.lease import Lease, LeaseStatus
            from models.payment import Payment, PaymentStatus
            from models.application import Application
            from sqlalchemy import func
            
            # Calculate analytics
            total_leases = Lease.query.filter_by(property_id=property_id).count()
            active_leases = Lease.query.filter_by(
                property_id=property_id, 
                status=LeaseStatus.ACTIVE
            ).count()
            
            total_applications = Application.query.filter_by(property_id=property_id).count()
            
            # Revenue analytics
            total_revenue = db.session.query(func.sum(Payment.amount))\
                .join(Lease)\
                .filter(
                    Lease.property_id == property_id,
                    Payment.status == PaymentStatus.COMPLETED
                ).scalar() or 0
            
            pending_revenue = db.session.query(func.sum(Payment.amount))\
                .join(Lease)\
                .filter(
                    Lease.property_id == property_id,
                    Payment.status == PaymentStatus.PENDING
                ).scalar() or 0
            
            # Occupancy rate (simplified - based on active leases)
            occupancy_rate = min(active_leases * 100, 100)  # Assuming 1 lease = 100% occupancy
            
            return jsonify({
                "property_id": property_id,
                "property_title": property.title,
                "total_leases": total_leases,
                "active_leases": active_leases,
                "total_applications": total_applications,
                "total_revenue": float(total_revenue),
                "pending_revenue": float(pending_revenue),
                "occupancy_rate": occupancy_rate,
                "current_status": property.availability_status.value
            }), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching property analytics: {str(e)}"}), 500