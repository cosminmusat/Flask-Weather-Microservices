import numbers
from flask import Flask, request, jsonify, Response
import json
import pymongo
from pymongo.collection import Collection
from datetime import datetime
from server import Server
import os

app = Flask(__name__)

@app.route('/api/countries', methods=['POST'])
def add_country():
    # done, tested in postman
    data = request.json

    if any(key not in ('nume', 'lat', 'lon') for key in data):
        return 'Bad Request', 400

    if not all(key in data for key in ('nume', 'lat', 'lon')):
        return 'Bad Request', 400

    if not (
        isinstance(data['nume'], str) and
        isinstance(data['lat'], numbers.Real) and
        isinstance(data['lon'], numbers.Real)
    ):
        return 'Bad Request', 400

    collection : Collection = Server.get_instance().get_db().get_collection('Countries')

    if collection.find_one({'nume_tara': data['nume']}):
        return 'Conflict', 409

    id = Server.get_instance().get_countries_counter()

    country = {
        'id': id,
        'nume_tara': data['nume'],
        'latitudine': data['lat'],
        'longitudine': data['lon']
    }

    collection.insert_one(country)
    return jsonify({'id': id}), 201

@app.route('/api/countries', methods=['GET'])
def get_countries():
    # done, tested in postman
    collection : Collection = Server.get_instance().get_db().get_collection('Countries')
    countries = list(collection.find({}, {'_id': False}))
    for country in countries:
        country['nume'] = country.pop('nume_tara')
        country['lat'] = country.pop('latitudine')
        country['lon'] = country.pop('longitudine')
        
    return Response(json.dumps(countries), mimetype='application/json'), 200

@app.route('/api/countries/<id>', methods=['PUT'])
def update_country(id):
    # done, tested in postman
    data = request.json

    id = int(id)

    if id <= 0:
        return 'Bad request', 400

    if any(key not in ('id', 'nume', 'lat', 'lon') for key in data):
        return 'Bad request', 400

    if not all(key in data for key in ('id', 'nume', 'lat', 'lon')):
        return 'Bad request', 400

    if not (
        isinstance(data['id'], int) and
        isinstance(data['nume'], str) and
        isinstance(data['lat'], numbers.Real) and
        isinstance(data['lon'], numbers.Real)
    ):
        return 'Bad request', 400

    if data['id'] != id:
        return 'Bad request', 400

    collection : Collection = Server.get_instance().get_db().get_collection('Countries')

    if not collection.find_one({'id': id}):
        return 'Not Found', 404
    
    document = collection.find_one({'nume_tara': data['nume']})

    if document and document['id'] != id:
        return 'Conflict', 409

    updated_country = {
        'nume_tara': data['nume'],
        'latitudine': data['lat'],
        'longitudine': data['lon']
    }

    collection.update_one({'id': id}, {'$set': updated_country})

    return 'OK', 200

@app.route('/api/countries/<id>', methods=['DELETE'])
def delete_country(id):
    # done, tested in postman
    id = int(id)

    if id <= 0:
        return 'Bad request', 400

    collection : Collection = Server.get_instance().get_db().get_collection('Countries')
    if not collection.find_one({'id': id}):
        return 'Not Found', 404

    # deleting all entries of cities and associated temperatures
    collection_cities : Collection = Server.get_instance().get_db().get_collection('Cities')
    collection_temperatures : Collection = Server.get_instance().get_db().get_collection('Temperatures')

    cities = list(collection_cities.find({'id_tara': id}))
    city_ids = [city['id'] for city in cities]

    collection_temperatures.delete_many({'idOras': {'$in': city_ids}})
    collection_cities.delete_many({'id_tara': id})
    collection.delete_one({'id': id})

    return 'OK', 200


@app.route('/api/cities', methods=['POST'])
def add_city():
    # done, tested in postman
    data = request.json

    if any(key not in ('idTara', 'nume', 'lat', 'lon') for key in data):
        return 'Bad request', 400

    if not all(key in data for key in ('idTara', 'nume', 'lat', 'lon')):
        return 'Bad request', 400

    if not (
        isinstance(data['idTara'], int) and
        isinstance(data['nume'], str) and
        isinstance(data['lat'], numbers.Real) and
        isinstance(data['lon'], numbers.Real)
    ):
        return 'Bad request', 400
    
    collection_countries : Collection = Server.get_instance().get_db().get_collection('Countries')

    if not collection_countries.find_one({'id': data['idTara']}):
        return 'Not found', 404

    collection_cities : Collection = Server.get_instance().get_db().get_collection('Cities')

    if collection_cities.find_one({'nume_oras': data['nume'], 'id_tara': data['idTara']}):
        return 'Conflict', 409

    id = Server.get_instance().get_cities_counter()
    city = {
        'id': id,
        'id_tara': data['idTara'],
        'nume_oras': data['nume'],
        'latitudine': data['lat'],
        'longitudine': data['lon']
    }
    collection_cities.insert_one(city)

    return {'id': id}, 201

@app.route('/api/cities', methods=['GET'])
def get_cities():
    # done, tested in postman
    collection : Collection = Server.get_instance().get_db().get_collection('Cities')
    cities = list(collection.find({}, {'_id': False}))
    for city in cities:
        city['idTara'] = city.pop('id_tara')
        city['nume'] = city.pop('nume_oras')
        city['lat'] = city.pop('latitudine')
        city['lon'] = city.pop('longitudine')
    return Response(json.dumps(cities), mimetype='application/json'), 200

@app.route('/api/cities/country/<id_Tara>', methods=['GET'])
def get_cities_by_country(id_Tara):
    # done, tested in postman

    id_Tara = int(id_Tara)

    collection : Collection = Server.get_instance().get_db().get_collection('Cities')
    cities = list(collection.find({'id_tara': id_Tara}, {'_id': False}))
    for city in cities:
        city['idTara'] = city.pop('id_tara')
        city['nume'] = city.pop('nume_oras')
        city['lat'] = city.pop('latitudine')
        city['lon'] = city.pop('longitudine')
    return Response(json.dumps(cities), mimetype='application/json'), 200

@app.route('/api/cities/<id>', methods=['PUT'])
def update_city(id):
    # done, tested in postman
    data = request.json

    id = int(id)

    if id <= 0:
        return 'Bad Request', 400

    if any(key not in ('id', 'idTara', 'nume', 'lat', 'lon') for key in data):
        return 'Bad Request', 400
    
    if not data or not all(key in data for key in ('id', 'idTara', 'nume', 'lat', 'lon')):
        return 'Bad Request', 400

    if not (
        isinstance(data['id'], int) and
        isinstance(data['idTara'], int) and
        isinstance(data['nume'], str) and
        isinstance(data['lat'], numbers.Real) and
        isinstance(data['lon'], numbers.Real)
    ):
        return 'Bad Request', 400

    if data['id'] != id:
        return 'Bad Request', 400
    
    collection_countries : Collection = Server.get_instance().get_db().get_collection('Countries')

    if not collection_countries.find_one({'id': data['idTara']}):
        return 'Not Found', 404

    collection_cities : Collection = Server.get_instance().get_db().get_collection('Cities')

    document = collection_cities.find_one({'nume_oras': data['nume'], 'id_tara': data['idTara']})

    if document and document['id'] != id:
        return 'Conflict', 409
    
    updated_city = {
        'id_tara': data['idTara'],
        'nume_oras': data['nume'],
        'latitudine': data['lat'],
        'longitudine': data['lon']
    }
    
    collection_cities.update_one({'id': id}, {'$set': updated_city})
    
    return 'OK', 200

@app.route('/api/cities/<id>', methods=['DELETE'])
def delete_city(id):
    # done, tested in postman
    id = int(id)

    if id <= 0:
        return 'Bad Request', 400

    collection_cities : Collection = Server.get_instance().get_db().get_collection('Cities')
    collection_temperatures : Collection = Server.get_instance().get_db().get_collection('Temperatures')

    if not collection_cities.find_one({'id': id}):
        return 'Not Found', 404

    collection_temperatures.delete_many({'idOras': id})
    collection_cities.delete_one({'id': id})

    return 'OK', 200

@app.route('/api/temperatures', methods=['POST'])
def add_temperature():
    # done, tested in postman
    data = request.json

    if any(key not in ('idOras', 'valoare') for key in data):
        return 'Bad Request', 400
    
    if not all(k in data for k in ('idOras', 'valoare')):
        return 'Bad Request', 400

    if not (
        isinstance(data['idOras'], int) and
        isinstance(data['valoare'], numbers.Real)
    ):
        return 'Bad Request', 400
    
    collection_cities : Collection = Server.get_instance().get_db().get_collection('Cities')
    
    if not collection_cities.find_one({'id': data['idOras']}):
        return 'Not Found', 404
    
    collection_temperatures : Collection = Server.get_instance().get_db().get_collection('Temperatures')

    timestamp = round(datetime.now().timestamp() * 1000)
    if collection_temperatures.find_one({'idOras': data['idOras'], 'timestamp': timestamp}):
        return 'Conflict', 409

    id = Server.get_instance().get_temperature_counter()
    temperature = {
        'id': id,
        'valoare': data['valoare'],
        'timestamp': timestamp,
        'idOras': data['idOras']
    }
    
    collection_temperatures.insert_one(temperature)
    
    return {'id': id}, 201

@app.route('/api/temperatures', methods=['GET'])
def get_temperatures():
    # done, tested in postman
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    from_date = request.args.get('from', type=str)
    until_date = request.args.get('until', type=str)

    collection_temperatures : Collection = Server.get_instance().get_db().get_collection('Temperatures')
    collection_cities : Collection = Server.get_instance().get_db().get_collection('Cities')

    results = []
    results.append(list(collection_temperatures.find({}, {'_id': False})))

    if lat is not None:
        cities = list(collection_cities.find({'latitudine': lat}))
        city_ids = [city['id'] for city in cities]
        lat_results = list(collection_temperatures.find({'idOras': {'$in': city_ids}}, {'_id': False}))
        results.append(lat_results)

    if lon is not None:
        cities = list(collection_cities.find({'longitudine': lon}))
        city_ids = [city['id'] for city in cities]
        lon_results = list(collection_temperatures.find({'idOras': {'$in': city_ids}}, {'_id': False}))
        results.append(lon_results)
    
    if from_date is not None:
        from_date = datetime.strptime(from_date, '%Y-%m-%d').timestamp() * 1000
        from_date_results = list(collection_temperatures.find({'timestamp': {'$gte': from_date}}, {'_id': False}))
        results.append(from_date_results)

    if until_date is not None:
        until_date = datetime.strptime(until_date, '%Y-%m-%d').timestamp() * 1000
        until_date_results = list(collection_temperatures.find({'timestamp': {'$lte': until_date}}, {'_id': False}))
        results.append(until_date_results)

    if results:
        # Find the intersection of results
        final_result = results[0]
        for result in results[1:]:
            final_result = [item for item in final_result if item in result]
    else:
        final_result = []

    for item in final_result:
        item['timestamp'] = datetime.fromtimestamp(item['timestamp'] / 1000).isoformat()
        del item['idOras']

    return Response(json.dumps(final_result), mimetype='application/json'), 200

@app.route('/api/temperatures/cities/<id_oras>', methods=['GET'])
def get_temperatures_by_city(id_oras):
    # done, tested in postman

    id_oras = int(id_oras)

    from_date = request.args.get('from', type=str)
    until_date = request.args.get('until', type=str)

    collection_temperatures : Collection = Server.get_instance().get_db().get_collection('Temperatures')

    results = []

    results.append(list(collection_temperatures.find({'idOras': id_oras}, {'_id': False})))

    if from_date is not None:
        from_date = datetime.strptime(from_date, '%Y-%m-%d').timestamp() * 1000
        from_date_results = list(collection_temperatures.find({'timestamp': {'$gte': from_date}}, {'_id': False}))
        results.append(from_date_results)

    if until_date is not None:
        until_date = datetime.strptime(until_date, '%Y-%m-%d').timestamp() * 1000
        until_date_results = list(collection_temperatures.find({'timestamp': {'$lte': until_date}}, {'_id': False}))
        results.append(until_date_results)

    if results:
        # Find the intersection of results
        final_result = results[0]
        for result in results[1:]:
            final_result = [item for item in final_result if item in result]
    else:
        final_result = []

    for item in final_result:
        item['timestamp'] = datetime.fromtimestamp(item['timestamp'] / 1000).isoformat()
        del item['idOras']

    return Response(json.dumps(final_result), mimetype='application/json'), 200

@app.route('/api/temperatures/countries/<id_tara>', methods=['GET'])
def get_temperatures_by_country(id_tara: int):
    # done, tested in postman

    id_tara = int(id_tara)

    from_date = request.args.get('from', type=str)
    until_date = request.args.get('until', type=str)

    collection_temperatures : Collection = Server.get_instance().get_db().get_collection('Temperatures')
    collection_cities : Collection = Server.get_instance().get_db().get_collection('Cities')

    cities = list(collection_cities.find({'id_tara': id_tara}))
    city_ids = [city['id'] for city in cities]

    results = []
    results.append(list(collection_temperatures.find({'idOras': {'$in': city_ids}}, {'_id': False})))
    
    if from_date is not None:
        from_date = datetime.strptime(from_date, '%Y-%m-%d').timestamp() * 1000
        from_date_results = list(collection_temperatures.find({'timestamp': {'$gte': from_date}}, {'_id': False}))
        results.append(from_date_results)
    
    if until_date is not None:
        until_date = datetime.strptime(until_date, '%Y-%m-%d').timestamp() * 1000
        until_date_results = list(collection_temperatures.find({'timestamp': {'$lte': until_date}}, {'_id': False}))
        results.append(until_date_results)

    if results:
        # Find the intersection of results
        final_result = results[0]
        for result in results[1:]:
            final_result = [item for item in final_result if item in result]
    else:
        final_result = []
    
    for item in final_result:
        item['timestamp'] = datetime.fromtimestamp(item['timestamp'] / 1000).isoformat()
        del item['idOras']

    return Response(json.dumps(final_result), mimetype='application/json'), 200

@app.route('/api/temperatures/<id>', methods=['PUT'])
def update_temperature(id):
    # done, tested in postman
    data = request.json

    id = int(id)

    if id <= 0:
        return 'Bad Request', 400

    if any(key not in ('id', 'idOras', 'valoare') for key in data):
        return 'Bad Request', 400

    if not all(key in data for key in ('id', 'idOras', 'valoare')):
        return 'Bad Request', 400

    if not (
        isinstance(data['id'], int) and
        isinstance(data['idOras'], int) and
        isinstance(data['valoare'], numbers.Real)
    ):
        return 'Bad Request', 400
    
    if data['id'] != id:
        return 'Bad Request', 400

    collection_cities : Collection = Server.get_instance().get_db().get_collection('Cities')

    if not collection_cities.find_one({'id': data['idOras']}):
        return 'Not Found', 404

    collection_temperatures : Collection = Server.get_instance().get_db().get_collection('Temperatures')

    if not collection_temperatures.find_one({'id': id}):
        return 'Not Found', 404
    
    document = collection_temperatures.find_one({'idOras': data['idOras'], 'timestamp': round(datetime.now().timestamp() * 1000)})

    if document and document['id'] != id:
        return 'Conflict', 409

    updated_temperature = {
        'idOras': data['idOras'],
        'valoare': data['valoare']
    }

    collection_temperatures.update_one({'id': id}, {'$set': updated_temperature})

    return 'OK', 200

@app.route('/api/temperatures/<id>', methods=['DELETE'])
def delete_temperature(id):
    # done, tested in postman
    id = int(id)

    if id <= 0:
        return 'Bad Request', 400

    collection : Collection = Server.get_instance().get_db().get_collection('Temperatures')

    if not collection.find_one({'id': id}):
        return 'Not Found', 404

    collection.delete_one({'id': id})

    return 'OK', 200

if __name__ == '__main__':
    client = pymongo.MongoClient(os.getenv('MONGODB_URI')) # Connect to the MongoDB server

    db = client[os.getenv('DATABASE_NAME')]

    Server.get_instance().set_db(db)

    collections = ['Countries', 'Cities', 'Temperatures']
    for collection in collections:
        if collection not in db.list_collection_names():
            db.create_collection(collection)
    
    db.get_collection('Countries').create_index('nume_tara', unique=True)
    db.get_collection('Cities').create_index([('id_tara', 1), ('nume_oras', 1)], unique=True)
    db.get_collection('Temperatures').create_index([('idOras', 1), ('timestamp', 1)], unique=True)

    app.run(host='0.0.0.0', port=5000, debug=True)