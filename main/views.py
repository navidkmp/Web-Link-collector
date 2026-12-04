from urllib.parse import urljoin
from django.contrib import messages
import requests
from bs4 import BeautifulSoup
from django.shortcuts import render, redirect
from .models import Link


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
        except requests.exceptions.Timeout:
            messages.error(request, "Connection timed out. Please try again.")

        except requests.exceptions.ConnectionError:
            messages.error(request, "Could not connect to the website. Check the URL.")

        except requests.exceptions.HTTPError:
            messages.error(request, "The website returned an HTTP error.")

        except requests.RequestException:
            messages.error(request, "Something went wrong while fetching the website.")
        return redirect('/')

    data = Link.objects.filter(session_key=key)
    return render(request, 'main/result.html', {'data': data})


def clear(request):
    key = get_key(request)
    Link.objects.filter(session_key=key).delete()
    return redirect('/')
