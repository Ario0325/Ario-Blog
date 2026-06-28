from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Count, Sum
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.core.cache import cache
from django.contrib.auth.views import (
    PasswordResetView, PasswordResetConfirmView, PasswordResetDoneView, PasswordResetCompleteView
)
from django.urls import reverse_lazy
from .forms import (
    LoginForm, RegisterForm, UserProfileForm,
    CustomPasswordResetForm, CustomSetPasswordForm, CustomPasswordChangeForm
)


def login_view(request):
    if request.user.is_authenticated:
        return redirect('Home_Module:home')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if not form.cleaned_data.get('remember_me'):
                request.session.set_expiry(0)
            messages.success(request, f'خوش آمدید {user.get_full_name() or user.username}!')
            next_url = request.GET.get('next', '')
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                return redirect(next_url)
            return redirect('Home_Module:home')
        else:
            messages.error(request, 'نام کاربری یا رمز عبور اشتباه است.')
    else:
        form = LoginForm()

    return render(request, 'Accounts_Module/login.html', {'form': form})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('Home_Module:home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'حساب کاربری شما با موفقیت ایجاد شد!')
            return redirect('Home_Module:home')
        else:
            messages.error(request, 'لطفاً خطاهای فرم را اصلاح کنید.')
    else:
        form = RegisterForm()

    return render(request, 'Accounts_Module/register.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'شما با موفقیت خارج شدید.')
    return redirect('Home_Module:home')


@login_required
def dashboard(request):
    from Blog_Module.models import Post, Comment
    profile = request.user.profile
    user_comments = Comment.objects.filter(user=request.user).select_related('post').order_by('-created_at')[:10]
    context = {
        'profile': profile,
        'user_comments': user_comments,
    }
    if request.user.is_staff:
        context['user_posts'] = Post.objects.filter(author=request.user).order_by('-created_at')[:10]
    return render(request, 'Accounts_Module/dashboard.html', context)


@login_required
def edit_profile(request):
    profile = request.user.profile

    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'پروفایل شما با موفقیت بروزرسانی شد.')
            return redirect('Accounts_Module:dashboard')
        else:
            messages.error(request, 'لطفاً خطاهای فرم را اصلاح کنید.')
    else:
        form = UserProfileForm(instance=profile)

    return render(request, 'Accounts_Module/edit_profile.html', {'form': form})


@login_required
def change_password(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'رمز عبور شما با موفقیت تغییر کرد.')
            return redirect('Accounts_Module:dashboard')
        else:
            messages.error(request, 'لطفاً خطاهای فرم را اصلاح کنید.')
    else:
        form = CustomPasswordChangeForm(request.user)

    return render(request, 'Accounts_Module/change_password.html', {'form': form})


def _get_greeting():
    hour = timezone.now().hour
    if hour < 12:
        return 'صبح بخیر'
    elif hour < 17:
        return 'عصر بخیر'
    else:
        return 'شب بخیر'


@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, 'شما دسترسی به پنل مدیریت ندارید.')
        return redirect('Home_Module:home')

    from Blog_Module.models import Post, Comment
    from Category_Module.models import Category
    from Core_Module.models import ContactMessage

    profile = request.user.profile
    total_posts = Post.objects.count()
    total_comments = Comment.objects.count()
    total_users = User.objects.count()
    now = timezone.now()
    total_views = Post.objects.filter(
        created_at__year=now.year, created_at__month=now.month
    ).aggregate(total=Sum('views_count'))['total'] or 0
    recent_posts = Post.objects.select_related('author', 'category').order_by('-created_at')[:5]
    recent_comments = Comment.objects.select_related('user', 'post').order_by('-created_at')[:5]
    popular_posts = Post.objects.filter(status='published').order_by('-views_count')[:5]
    categories = Category.objects.annotate(posts_count=Count('posts'))

    pending_comments_count = Comment.objects.filter(is_approved=False).count()
    approved_comments_count = Comment.objects.filter(is_approved=True).count()
    unread_messages_count = ContactMessage.objects.filter(is_read=False).count()
    published_posts_count = Post.objects.filter(status='published').count()
    draft_posts_count = Post.objects.filter(status='draft').count()

    recent_activities = []
    for c in Comment.objects.select_related('post').order_by('-created_at')[:3]:
        status_type = 'warning' if not c.is_approved else 'comment'
        recent_activities.append({
            'icon': 'bx-comment' if c.is_approved else 'bx-comment-dots',
            'type': status_type,
            'text': '<strong>' + c.name + '</strong> نظر جدیدی ثبت کرد' + (' (در انتظار تایید)' if not c.is_approved else ''),
            'time': c.created_at,
        })
    for m in ContactMessage.objects.order_by('-created_at')[:2]:
        recent_activities.append({
            'icon': 'bx-envelope',
            'type': 'message' if not m.is_read else 'post',
            'text': '<strong>' + m.name + '</strong> پیام جدیدی ارسال کرد: ' + m.subject[:30],
            'time': m.created_at,
        })
    for p in Post.objects.order_by('-created_at')[:2]:
        recent_activities.append({
            'icon': 'bx-file',
            'type': 'post',
            'text': 'مقاله <strong>' + p.title[:30] + '</strong> ایجاد شد',
            'time': p.created_at,
        })
    recent_activities.sort(key=lambda x: x['time'], reverse=True)

    context = {
        'profile': profile,
        'greeting': _get_greeting(),
        'total_posts': total_posts,
        'total_comments': total_comments,
        'total_users': total_users,
        'total_views': f'{total_views / 1000:.1f}K' if total_views >= 1000 else total_views,
        'recent_posts': recent_posts,
        'recent_comments': recent_comments,
        'popular_posts': popular_posts,
        'categories': categories,
        'pending_comments_count': pending_comments_count,
        'approved_comments_count': approved_comments_count,
        'unread_messages_count': unread_messages_count,
        'published_posts_count': published_posts_count,
        'draft_posts_count': draft_posts_count,
        'recent_activities': recent_activities,
    }
    return render(request, 'Accounts_Module/admin_dashboard.html', context)


@login_required
def admin_posts(request):
    if not request.user.is_staff:
        return redirect('Home_Module:home')
    from Blog_Module.models import Post
    from django.core.paginator import Paginator
    profile = request.user.profile
    posts_list = Post.objects.select_related('author', 'category').order_by('-created_at')
    paginator = Paginator(posts_list, 20)
    page = request.GET.get('page')
    posts = paginator.get_page(page)
    return render(request, 'Accounts_Module/admin_posts.html', {'profile': profile, 'posts': posts})


@login_required
def admin_comments(request):
    if not request.user.is_staff:
        return redirect('Home_Module:home')
    from Blog_Module.models import Comment
    from django.core.paginator import Paginator
    profile = request.user.profile
    comments_list = Comment.objects.select_related('user', 'post').order_by('-created_at')
    paginator = Paginator(comments_list, 20)
    page = request.GET.get('page')
    comments = paginator.get_page(page)
    return render(request, 'Accounts_Module/admin_comments.html', {'profile': profile, 'comments': comments})


@login_required
def admin_categories(request):
    if not request.user.is_staff:
        return redirect('Home_Module:home')
    from Category_Module.models import Category
    profile = request.user.profile
    categories = Category.objects.annotate(posts_count=Count('posts')).order_by('ordering', 'title')
    return render(request, 'Accounts_Module/admin_categories.html', {'profile': profile, 'categories': categories})


@login_required
def admin_users(request):
    if not request.user.is_staff:
        return redirect('Home_Module:home')
    from django.core.paginator import Paginator
    profile = request.user.profile
    users_list = User.objects.select_related('profile').order_by('-date_joined')
    paginator = Paginator(users_list, 20)
    page = request.GET.get('page')
    users = paginator.get_page(page)
    return render(request, 'Accounts_Module/admin_users.html', {'profile': profile, 'users': users})


@login_required
def admin_messages(request):
    if not request.user.is_staff:
        return redirect('Home_Module:home')
    from Core_Module.models import ContactMessage
    from django.core.paginator import Paginator
    profile = request.user.profile
    messages_list = ContactMessage.objects.order_by('-created_at')
    paginator = Paginator(messages_list, 20)
    page = request.GET.get('page')
    messages_page = paginator.get_page(page)
    return render(request, 'Accounts_Module/admin_messages.html', {'profile': profile, 'messages': messages_page})


@login_required
def admin_message_detail(request, pk):
    if not request.user.is_staff:
        return redirect('Home_Module:home')
    from Core_Module.models import ContactMessage
    message = get_object_or_404(ContactMessage, pk=pk)
    if not message.is_read:
        message.is_read = True
        message.save(update_fields=['is_read'])
    profile = request.user.profile
    return render(request, 'Accounts_Module/admin_message_detail.html', {'profile': profile, 'message': message})


@login_required
def admin_message_delete(request, pk):
    if not _staff_required(request):
        return redirect('Home_Module:home')
    from Core_Module.models import ContactMessage
    message = get_object_or_404(ContactMessage, pk=pk)
    if request.method == 'POST':
        message.delete()
        messages.success(request, 'پیام با موفقیت حذف شد.')
        return redirect('Accounts_Module:admin_messages')
    return render(request, 'Accounts_Module/admin_confirm_delete.html', {
        'profile': request.user.profile, 'object': message, 'type': 'پیام',
        'cancel_url': 'Accounts_Module:admin_messages'
    })


@login_required
def admin_media(request):
    if not request.user.is_staff:
        return redirect('Home_Module:home')
    profile = request.user.profile
    return render(request, 'Accounts_Module/admin_media.html', {'profile': profile})


@login_required
def admin_settings(request):
    if not request.user.is_staff:
        return redirect('Home_Module:home')
    from .admin_forms import AdminSettingsForm
    from Core_Module.models import SiteSettings
    from django.core.cache import cache
    profile = request.user.profile
    settings_obj = SiteSettings.load()
    if request.method == 'POST':
        form = AdminSettingsForm(request.POST, request.FILES, instance=settings_obj)
        if form.is_valid():
            form.save()
            cache.delete('site_settings')
            messages.success(request, 'تنظیمات با موفقیت ذخیره شد.')
            return redirect('Accounts_Module:admin_settings')
    else:
        form = AdminSettingsForm(instance=settings_obj)
    return render(request, 'Accounts_Module/admin_settings.html', {'profile': profile, 'form': form})


def _staff_required(request):
    if not request.user.is_staff:
        messages.error(request, 'شما دسترسی به پنل مدیریت ندارید.')
        return False
    return True


# --- Post CRUD ---

@login_required
def admin_post_create(request):
    if not _staff_required(request):
        return redirect('Home_Module:home')
    from .admin_forms import AdminPostForm
    profile = request.user.profile
    if request.method == 'POST':
        form = AdminPostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, 'مقاله با موفقیت ایجاد شد.')
            return redirect('Accounts_Module:admin_posts')
    else:
        form = AdminPostForm()
    return render(request, 'Accounts_Module/admin_post_form.html', {
        'profile': profile, 'form': form, 'editing': False
    })


@login_required
def admin_post_edit(request, pk):
    if not _staff_required(request):
        return redirect('Home_Module:home')
    from Blog_Module.models import Post
    from .admin_forms import AdminPostForm
    profile = request.user.profile
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        form = AdminPostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'مقاله با موفقیت ویرایش شد.')
            return redirect('Accounts_Module:admin_posts')
    else:
        form = AdminPostForm(instance=post)
    return render(request, 'Accounts_Module/admin_post_form.html', {
        'profile': profile, 'form': form, 'post': post, 'editing': True
    })


@login_required
def admin_post_delete(request, pk):
    if not _staff_required(request):
        return redirect('Home_Module:home')
    from Blog_Module.models import Post
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'مقاله با موفقیت حذف شد.')
        return redirect('Accounts_Module:admin_posts')
    return render(request, 'Accounts_Module/admin_confirm_delete.html', {
        'profile': request.user.profile, 'object': post, 'type': 'مقاله',
        'cancel_url': 'Accounts_Module:admin_posts'
    })


# --- Category CRUD ---

@login_required
def admin_category_create(request):
    if not _staff_required(request):
        return redirect('Home_Module:home')
    from .admin_forms import AdminCategoryForm
    profile = request.user.profile
    if request.method == 'POST':
        form = AdminCategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'دسته‌بندی با موفقیت ایجاد شد.')
            return redirect('Accounts_Module:admin_categories')
    else:
        form = AdminCategoryForm()
    return render(request, 'Accounts_Module/admin_category_form.html', {
        'profile': profile, 'form': form, 'editing': False
    })


@login_required
def admin_category_edit(request, pk):
    if not _staff_required(request):
        return redirect('Home_Module:home')
    from Category_Module.models import Category
    from .admin_forms import AdminCategoryForm
    profile = request.user.profile
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = AdminCategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'دسته‌بندی با موفقیت ویرایش شد.')
            return redirect('Accounts_Module:admin_categories')
    else:
        form = AdminCategoryForm(instance=category)
    return render(request, 'Accounts_Module/admin_category_form.html', {
        'profile': profile, 'form': form, 'category': category, 'editing': True
    })


@login_required
def admin_category_delete(request, pk):
    if not _staff_required(request):
        return redirect('Home_Module:home')
    from Category_Module.models import Category
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'دسته‌بندی با موفقیت حذف شد.')
        return redirect('Accounts_Module:admin_categories')
    return render(request, 'Accounts_Module/admin_confirm_delete.html', {
        'profile': request.user.profile, 'object': category, 'type': 'دسته‌بندی',
        'cancel_url': 'Accounts_Module:admin_categories'
    })


# --- Comment Actions ---

@login_required
def admin_comment_approve(request, pk):
    if not _staff_required(request):
        return redirect('Home_Module:home')
    if request.method != 'POST':
        return redirect('Accounts_Module:admin_comments')
    from Blog_Module.models import Comment
    comment = get_object_or_404(Comment, pk=pk)
    comment.is_approved = True
    comment.save()
    messages.success(request, 'نظر تایید شد.')
    return redirect('Accounts_Module:admin_comments')


@login_required
def admin_comment_delete(request, pk):
    if not _staff_required(request):
        return redirect('Home_Module:home')
    from Blog_Module.models import Comment
    comment = get_object_or_404(Comment, pk=pk)
    if request.method == 'POST':
        comment.delete()
        messages.success(request, 'نظر با موفقیت حذف شد.')
        return redirect('Accounts_Module:admin_comments')
    return render(request, 'Accounts_Module/admin_confirm_delete.html', {
        'profile': request.user.profile, 'object': comment, 'type': 'نظر',
        'cancel_url': 'Accounts_Module:admin_comments'
    })


class CustomPasswordResetView(PasswordResetView):
    form_class = CustomPasswordResetForm
    template_name = 'Accounts_Module/password_reset.html'
    email_template_name = 'Accounts_Module/password_reset_email.html'
    subject_template_name = 'Accounts_Module/password_reset_subject.txt'
    success_url = reverse_lazy('Accounts_Module:password_reset_done')


class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'Accounts_Module/password_reset_done.html'


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    form_class = CustomSetPasswordForm
    template_name = 'Accounts_Module/password_reset_confirm.html'
    success_url = reverse_lazy('Accounts_Module:password_reset_complete')


class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'Accounts_Module/password_reset_complete.html'
