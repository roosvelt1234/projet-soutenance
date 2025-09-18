from threading import local

_thread_locals = local()

def get_current_request():
    """
    Retourne la requête actuelle stockée dans le thread local
    """
    return getattr(_thread_locals, 'request', None)

class RequestMiddleware:
    """
    Middleware pour stocker la requête actuelle dans le thread local
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Stocker la requête dans le thread local
        _thread_locals.request = request
        
        response = self.get_response(request)
        
        # Nettoyer après la requête
        if hasattr(_thread_locals, 'request'):
            delattr(_thread_locals, 'request')
        
        return response