from django.shortcuts import render, redirect
import requests
from bs4 import BeautifulSoup
from .models import Link
from urllib.parse import urljoin

def get_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def scrape(request):
    key = get_key(request)

    if request.method == 'POST':
        site = request.POST.get('site', default='').strip()
        if not site.startswith(('http://', 'https://')):
            site = 'https://' + site
        try:
            page = requests.get(site, timeout=10)
            soup = BeautifulSoup(page.text, 'html.parser')
            for link in soup.find_all('a'):
                link_address = link.get('href')
                link_text = link.get_text(strip=True)
                if link_address and link_text:
                    link_address = urljoin(site, link_address)
                    Link.objects.create(
                        session_key=key,
                        address=link_address,
                        name=link_text,
                    )
        except requests.RequestException:
            pass
        return redirect('/')

    data = Link.objects.filter(session_key=key)
    return render(request, 'main/result.html', {'data': data})


def clear(request):
    key = get_key(request)
    Link.objects.filter(session_key=key).delete()
    return redirect('/')