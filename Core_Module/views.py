from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Newsletter, ContactMessage, SiteSettings, TeamMember


def handler404(request, exception):
    return render(request, 'Core_Module/404.html', status=404)


def handler500(request):
    return render(request, 'Core_Module/500.html', status=500)


def handler403(request, exception):
    return render(request, 'Core_Module/403.html', status=403)


def contact_page(request):
    settings = SiteSettings.load()
    return render(request, 'Core_Module/contact.html', {'settings': settings})


def about_page(request):
    settings = SiteSettings.load()
    team = TeamMember.objects.all()
    return render(request, 'Core_Module/about.html', {
        'settings': settings,
        'team': team,
    })


def newsletter_subscribe(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        if email:
            if Newsletter.objects.filter(email=email).exists():
                messages.warning(request, 'شما قبلاً در خبرنامه عضو شده‌اید.')
            else:
                Newsletter.objects.create(email=email)
                messages.success(request, 'عضویت شما در خبرنامه با موفقیت انجام شد.')
        else:
            messages.error(request, 'لطفاً ایمیل خود را وارد کنید.')
    return redirect(request.META.get('HTTP_REFERER', 'Home_Module:home'))


def contact_submit(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        if name and email and message:
            ContactMessage.objects.create(
                name=name, email=email,
                subject=subject, message=message
            )
            messages.success(request, 'پیام شما با موفقیت ارسال شد. به زودی پاسخ خواهیم داد.')
            return redirect('Core_Module:contact')
        else:
            messages.error(request, 'لطفاً فیلدهای الزامی را پر کنید.')

    return redirect('Core_Module:contact')
