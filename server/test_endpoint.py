#!/usr/bin/env python3
"""
Test endpoint to bypass model issues
"""

from flask import Flask, jsonify
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
from flask_cors import CORS
import sqlite3
import json
import os

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = "your-secret-key-here"
CORS(app)
jwt = JWTManager(app)

@app.route('/test/manager/properties', methods=['GET'])
@jwt_required()
def get_manager_properties_direct():
    """Direct database query to get manager properties"""
    try:
        current_user_id = get_jwt_identity()
        
        # Direct SQLite query
        db_path = os.path.join(os.path.dirname(__file__), 'real_estate.db')
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row  # This enables column access by name
        cursor = conn.cursor()
        
        # Query properties and locations
        query = """
        SELECT 
            p.id,
            p.name,
            p.description,
            p.propertyType as property_type,
            p.beds,
            p.baths,
            p.squareFeet as square_feet,
            p.pricePerMonth as price_per_month,
            p.securityDeposit as security_deposit,
            p.applicationFee as application_fee,
            p.isParkingIncluded as is_parking_included,
            p.isPetsAllowed as is_pets_allowed,
            p.photoUrls as photo_urls,
            p.amenities,
            p.highlights,
            p.averageRating as average_rating,
            p.numberOfReviews as number_of_reviews,
            l.address,
            l.city,
            l.state,
            l.postalCode as postal_code,
            l.country
        FROM Property p
        JOIN Location l ON p.locationId = l.id
        WHERE p.manager_id = ?
        ORDER BY p.postedDate DESC
        """
        
        cursor.execute(query, (current_user_id,))
        rows = cursor.fetchall()
        
        # Convert to list of dictionaries
        properties = []
        for row in rows:
            # Parse JSON fields
            photo_urls = json.loads(row['photo_urls']) if row['photo_urls'] else []
            amenities = json.loads(row['amenities']) if row['amenities'] else []
            highlights = json.loads(row['highlights']) if row['highlights'] else []
            
            prop = {
                'id': row['id'],
                'name': row['name'],
                'title': row['name'],  # Alias
                'description': row['description'],
                'property_type': row['property_type'],
                'beds': row['beds'],
                'bedrooms': row['beds'],  # Alias
                'baths': float(row['baths']) if row['baths'] else 0,
                'bathrooms': float(row['baths']) if row['baths'] else 0,  # Alias
                'square_feet': row['square_feet'],
                'price_per_month': float(row['price_per_month']) if row['price_per_month'] else 0,
                'pricePerMonth': float(row['price_per_month']) if row['price_per_month'] else 0,  # Alias
                'rent_amount': float(row['price_per_month']) if row['price_per_month'] else 0,  # Alias
                'security_deposit': float(row['security_deposit']) if row['security_deposit'] else 0,
                'application_fee': float(row['application_fee']) if row['application_fee'] else 0,
                'is_parking_included': bool(row['is_parking_included']),
                'parking_available': bool(row['is_parking_included']),  # Alias
                'is_pets_allowed': bool(row['is_pets_allowed']),
                'pets_allowed': bool(row['is_pets_allowed']),  # Alias
                'photoUrls': photo_urls,
                'photo_urls': photo_urls,  # Alias
                'amenities': amenities,
                'highlights': highlights,
                'average_rating': float(row['average_rating']) if row['average_rating'] else 0,
                'averageRating': float(row['average_rating']) if row['average_rating'] else 0,  # Alias
                'number_of_reviews': int(row['number_of_reviews']) if row['number_of_reviews'] else 0,
                'numberOfReviews': int(row['number_of_reviews']) if row['number_of_reviews'] else 0,  # Alias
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
        return jsonify({"message": f"Error fetching properties: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)