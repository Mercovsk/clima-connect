from django.conf import settings
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.shortcuts import render
from django.utils.decorators import method_decorator
from django.views import View

import asyncio, environ, httpx, json, logging

logger = logging.getLogger(__name__)
env = environ.Env()
env.read_env(settings.BASE_DIR / '.env')

async def weather_view(request):
    logger.info(env)
    cities = ['Bacoor']
    BASE_URL = 'https://api.openweathermap.org/data/2.5/weather'
    async with httpx.AsyncClient() as client:
        tasks = [client.get(f"{BASE_URL}?q={city}&appid={env('OWM_API_KEY')}") for city in cities]
        responses = await asyncio.gather(*tasks)
        data = [r.json() for r in responses]
    return JsonResponse({
        'weather': data
    })

@method_decorator(csrf_exempt, name='dispatch')
class UserView(View):
    def get(self, request, pk=None, *args, **kwargs):
        if pk:
            user = User.objects.filter(pk=pk).first()
            if user:
                return JsonResponse({
                    'id': user.id,
                    'username': user.username,
                    'email': user.email
                })
            return JsonResponse({'error': 'User not found'}, status=404)
        
        users = list(User.objects.all().values('id', 'username', 'email'))
        return JsonResponse({
            'users': users
        })
    
    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        username = data.get('username', None)
        email = data.get('email', '')
        password = data.get('password', None)
        repeat_password = data.get('repeat_password', None)

        if not username:
            return JsonResponse({'error': 'Username is required'}, status=404)
        
        if not password or not repeat_password:
            return JsonResponse({'error': 'Password and Repeat Password are required'}, status=404)
        
        if password != repeat_password:
            return JsonResponse({'error': 'Password and Repeat Password should be the same.'}, status=404)
        
        user = User.objects.create(username=username, email=email, password=password)

        return JsonResponse({
            'id': user.id,
            'username': user.username,
            'email': user.email
        })
    
    def put(self, request, pk=None, *args, **kwargs):
        if not pk:
            return JsonResponse({'error': 'User ID is required.'}, status=400)
        
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return JsonResponse({'error': 'User not found.'}, status=404)
        
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        
        new_username = data.get('username', None)
        new_email = data.get('email', '')

        if new_username or new_username != '' or new_username != user.username:
            if User.objects.filter(username=new_username).exclude(pk=user.pk).exists():
                return JsonResponse({'error': 'Please choose a different username.'}, status=400)
            
            user.username = new_username

        if new_email or new_email != '' or new_email != user.email:
            if User.objects.filter(email=new_email).exclude(pk=user.pk).exists():
                return JsonResponse({'error': 'Please choose a different email.'}, status=400)
            
            user.email = new_email

        user.save()

        return JsonResponse({'message': 'User has been updated.'}, status=201)
    
    def delete(self, request, pk=None, *args, **kwargs):
        if not pk:
            return JsonResponse({'error': 'User ID is required'}, status=400)
        
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return JsonResponse({'error': 'User not found'}, status=404)
        
        user.delete()

        return JsonResponse({}, status=204)
    
def index_view(request):
    return render(request, 'index.html')