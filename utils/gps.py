from math import radians, cos, sin, asin, sqrt

def haversine(lat1, lon1, lat2, lon2):
    """
    Calcule la distance en mètres entre deux points GPS
    Utilise la formule haversine pour la précision
    """
    R = 6371000  # rayon de la Terre en mètres
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    return 2 * R * asin(sqrt(a))

def get_site_if_in_range(user_lat, user_lon, sites):
    """
    Retourne le site si l'utilisateur est dans le rayon, sinon None
    """
    for site in sites:
        distance = haversine(user_lat, user_lon, site.latitude, site.longitude)
        if distance <= site.rayon_km * 1000:  # converti en mètres
            return site
    return None

def is_user_in_site(user_lat, user_lon, site):
    """
    Vérifie si un utilisateur est dans un site spécifique
    """
    distance = haversine(user_lat, user_lon, site.latitude, site.longitude)
    return distance <= site.rayon_km * 1000

def get_distance_to_site(user_lat, user_lon, site):
    """
    Retourne la distance en mètres entre l'utilisateur et un site
    """
    return haversine(user_lat, user_lon, site.latitude, site.longitude)