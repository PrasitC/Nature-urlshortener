from django.shortcuts import redirect, render
from django.urls import reverse
from django.http import Http404
from django.utils import timezone
import datetime

from .models import ShortenedURL


def home(request):
    short_url = None
    error = None
    if request.method == 'POST':
        original_url = request.POST.get('original_url')
        alias = request.POST.get('alias', '').strip() or None
        expiration_raw = request.POST.get('expiration', '').strip() or None
        expiration_dt = None

        if expiration_raw:
            try:
                # HTML datetime-local gives strings like 'YYYY-MM-DDTHH:MM'
                expiration_dt = datetime.datetime.fromisoformat(expiration_raw)
                if timezone.is_naive(expiration_dt):
                    expiration_dt = timezone.make_aware(expiration_dt, timezone.get_current_timezone())
            except ValueError:
                error = 'Invalid expiration datetime format.'

        if not error:
            if alias:
                # user provided an alias — ensure it's not already used
                if ShortenedURL.objects.filter(short_code=alias).exists():
                    error = 'Alias already in use. Please choose another.'
                else:
                    obj = ShortenedURL.objects.create(original_url=original_url, short_code=alias, expiration=expiration_dt)
            else:
                # no alias: try to find an existing non-expired shortened url for the same original
                candidates = ShortenedURL.objects.filter(original_url=original_url).order_by('-created_at')
                obj = None
                for c in candidates:
                    if not c.is_expired():
                        obj = c
                        break
                if not obj:
                    obj = ShortenedURL.objects.create(original_url=original_url, expiration=expiration_dt)

            if not error:
                short_url = request.build_absolute_uri(reverse('redirect_short_url', args=[obj.short_code]))

    return render(request, 'home.html', {'short_url': short_url, 'error': error})


def redirect_short_url(request, short_code):
    try:
        obj = ShortenedURL.objects.get(short_code=short_code)
    except ShortenedURL.DoesNotExist:
        raise Http404('Short URL not found')

    if obj.is_expired():
        raise Http404('This short link has expired')

    return redirect(obj.original_url)
