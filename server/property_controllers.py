from flask import request, jsonify
from models_real_estate import db, Property, Location, Manager, Tenant, Application, ApplicationStatus, PropertyType, Amenity, Highlight
from sqlalchemy import and_, or_
from datetime import datetime

def get_properties():
    """Get properties with optional filtering"""
    try:
        # Get query parameters
        favorite_ids = request.args.get('favoriteIds')
        price_min = request.args.get('priceMin', type=float)
        price_max = request.args.get('priceMax', type=float)
        beds = request.args.get('beds', type=int)
        baths = request.args.get('baths', type=float)
        property_type = request.args.get('propertyType')
        square_feet_min = request.args.get('squareFeetMin', type=int)
        square_feet_max = request.args.get('squareFeetMax', type=int)
        amenities = request.args.get('amenities')
        latitude = request.args.get('latitude', type=float)
        longitude = request.args.get('longitude', type=float)
        search = request.args.get('search')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('perPage', 20, type=int)

        # Build query
        query = Property.query.join(Location).join(Manager)

        # Apply filters
        if favorite_ids:
            favorite_list = [int(id.strip()) for id in favorite_ids.split(',')]
            query = query.filter(Property.id.in_(favorite_list))

        if price_min is not None:
            query = query.filter(Property.price_per_month >= price_min)

        if price_max is not None:
            query = query.filter(Property.price_per_month <= price_max)

        if beds is not None:
            query = query.filter(Property.beds >= beds)

        if baths is not None:
            query = query.filter(Property.baths >= baths)

        if property_type and property_type != 'any':
            try:
                property_type_enum = PropertyType(property_type)
                query = query.filter(Property.property_type == property_type_enum)
            except ValueError:
                pass

        if square_feet_min is not None:
            query = query.filter(Property.square_feet >= square_feet_min)

        if square_feet_max is not None:
            query = query.filter(Property.square_feet <= square_feet_max)

        if amenities:
            amenity_list = amenities.split(',')
            for amenity in amenity_list:
                if amenity.strip():
                    query = query.filter(Property.amenities.any(amenity.strip()))

        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Property.name.ilike(search_term),
                    Property.description.ilike(search_term),
                    Location.city.ilike(search_term),
                    Location.state.ilike(search_term),
                    Location.address.ilike(search_term)
                )
            )

        # Apply location-based filtering if coordinates provided
        if latitude is not None and longitude is not None:
            # Simple distance filtering (you can implement more sophisticated geo-queries)
            distance_threshold = 50  # miles
            lat_range = distance_threshold / 69.0  # Approximate miles per degree latitude
            lon_range = distance_threshold / (69.0 * abs(latitude * 0.017453292519943295))  # Adjust for longitude
            
            query = query.filter(
                and_(
                    Location.latitude.between(latitude - lat_range, latitude + lat_range),
                    Location.longitude.between(longitude - lon_range, longitude + lon_range)
                )
            )

        # Order by posted date (newest first)
        query = query.order_by(Property.posted_date.desc())

        # Paginate
        properties = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )

        # Convert to dict
        result = {
            'properties': [prop.to_dict() for prop in properties.items],
            'total': properties.total,
            'pages': properties.pages,
            'current_page': page,
            'per_page': per_page,
            'has_next': properties.has_next,
            'has_prev': properties.has_prev
        }

        return jsonify(result), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching properties: {str(e)}"}), 500

def get_property_by_id(property_id):
    """Get a single property by ID with full details"""
    try:
        property = Property.query.options(
            db.joinedload(Property.location),
            db.joinedload(Property.manager)
        ).get(property_id)

        if not property:
            return jsonify({"message": "Property not found"}), 404

        return jsonify(property.to_dict()), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching property: {str(e)}"}), 500

def create_property():
    """Create a new property (Manager only)"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'description', 'pricePerMonth', 'securityDeposit', 
                          'applicationFee', 'beds', 'baths', 'squareFeet', 'propertyType', 
                          'location', 'managerId']
        
        for field in required_fields:
            if field not in data:
                return jsonify({"message": f"Missing required field: {field}"}), 400

        # Create or find location
        location_data = data['location']
        location = Location.query.filter_by(
            address=location_data['address'],
            city=location_data['city'],
            state=location_data['state'],
            country=location_data.get('country', 'USA'),
            postal_code=location_data['postalCode']
        ).first()

        if not location:
            location = Location(
                address=location_data['address'],
                city=location_data['city'],
                state=location_data['state'],
                country=location_data.get('country', 'USA'),
                postal_code=location_data['postalCode'],
                latitude=location_data.get('latitude'),
                longitude=location_data.get('longitude')
            )
            db.session.add(location)
            db.session.flush()  # Get the ID

        # Verify manager exists
        manager = Manager.query.get(data['managerId'])
        if not manager:
            return jsonify({"message": "Manager not found"}), 404

        # Create property
        property = Property(
            name=data['name'],
            description=data['description'],
            price_per_month=data['pricePerMonth'],
            security_deposit=data['securityDeposit'],
            application_fee=data['applicationFee'],
            photo_urls=data.get('photoUrls', []),
            amenities=data.get('amenities', []),
            highlights=data.get('highlights', []),
            is_pets_allowed=data.get('isPetsAllowed', False),
            is_parking_included=data.get('isParkingIncluded', False),
            beds=data['beds'],
            baths=data['baths'],
            square_feet=data['squareFeet'],
            property_type=PropertyType(data['propertyType']),
            location_id=location.id,
            manager_id=data['managerId']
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

def update_property(property_id):
    """Update an existing property (Manager only)"""
    try:
        property = Property.query.get(property_id)
        if not property:
            return jsonify({"message": "Property not found"}), 404

        data = request.get_json()

        # Update fields that are provided
        updateable_fields = {
            'name': 'name',
            'description': 'description',
            'pricePerMonth': 'price_per_month',
            'securityDeposit': 'security_deposit',
            'applicationFee': 'application_fee',
            'photoUrls': 'photo_urls',
            'amenities': 'amenities',
            'highlights': 'highlights',
            'isPetsAllowed': 'is_pets_allowed',
            'isParkingIncluded': 'is_parking_included',
            'beds': 'beds',
            'baths': 'baths',
            'squareFeet': 'square_feet'
        }

        for json_field, db_field in updateable_fields.items():
            if json_field in data:
                setattr(property, db_field, data[json_field])

        if 'propertyType' in data:
            property.property_type = PropertyType(data['propertyType'])

        # Update location if provided
        if 'location' in data:
            location_data = data['location']
            if property.location:
                for field, value in location_data.items():
                    if field == 'postalCode':
                        property.location.postal_code = value
                    elif hasattr(property.location, field):
                        setattr(property.location, field, value)

        db.session.commit()

        return jsonify({
            "message": "Property updated successfully",
            "property": property.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error updating property: {str(e)}"}), 500

def delete_property(property_id):
    """Delete a property (Manager only)"""
    try:
        property = Property.query.get(property_id)
        if not property:
            return jsonify({"message": "Property not found"}), 404

        db.session.delete(property)
        db.session.commit()

        return jsonify({"message": "Property deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error deleting property: {str(e)}"}), 500

def get_manager_properties(manager_id):
    """Get all properties managed by a specific manager"""
    try:
        properties = Property.query.filter_by(manager_id=manager_id).order_by(
            Property.posted_date.desc()
        ).all()

        return jsonify([prop.to_dict() for prop in properties]), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching manager properties: {str(e)}"}), 500

def toggle_favorite():
    """Toggle favorite status for a tenant"""
    try:
        data = request.get_json()
        tenant_id = data.get('tenantId')
        property_id = data.get('propertyId')

        if not tenant_id or not property_id:
            return jsonify({"message": "tenantId and propertyId are required"}), 400

        tenant = Tenant.query.get(tenant_id)
        property = Property.query.get(property_id)

        if not tenant or not property:
            return jsonify({"message": "Tenant or Property not found"}), 404

        # Check if already favorited
        if property in tenant.favorites:
            tenant.favorites.remove(property)
            is_favorite = False
            message = "Property removed from favorites"
        else:
            tenant.favorites.append(property)
            is_favorite = True
            message = "Property added to favorites"

        db.session.commit()

        return jsonify({
            "message": message,
            "isFavorite": is_favorite
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error toggling favorite: {str(e)}"}), 500

def get_tenant_favorites(tenant_id):
    """Get all favorite properties for a tenant"""
    try:
        tenant = Tenant.query.get(tenant_id)
        if not tenant:
            return jsonify({"message": "Tenant not found"}), 404

        favorites = [prop.to_dict() for prop in tenant.favorites]
        return jsonify(favorites), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching favorites: {str(e)}"}), 500