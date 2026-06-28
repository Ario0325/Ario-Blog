# Ario Blog — Project Skill Guide

> **Django 4.2 Persian Blog Platform** | RTL | Modular Architecture | CKEditor

---

## 1. Project Overview

Ario Blog is a production-ready Persian (Farsi) blog platform built with Django 4.2. It uses server-side rendering with Django Templates, RTL layout, and a modular app architecture. The project includes a full admin panel, blog with comments, category system, user management, newsletter, contact form, and SEO features (sitemap, robots.txt).

### Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 4.2, Python 3.x |
| Database | SQLite (development) |
| Rich Text | CKEditor (django-ckeditor) |
| Frontend | Bootstrap 4 RTL, jQuery, Owl Carousel |
| Fonts | Vazir, IRANSans, Dana (Persian) |
| Icons | Boxicons, Font Awesome, Line Awesome |
| Image Processing | Pillow (PIL) |

---

## 2. Project Structure

```
My blog/
├── manage.py                          # Django management script
├── db.sqlite3                         # SQLite database
├── Ario_Blog/                         # Project settings (Django project)
│   ├── settings.py                    # Main configuration
│   ├── urls.py                        # Root URL routing
│   ├── wsgi.py / asgi.py
│
├── Home_Module/                       # Landing page
├── Blog_Module/                       # Posts, comments, tags, search, sitemap
├── Category_Module/                   # Hierarchical categories
├── Accounts_Module/                   # Auth, profiles, full admin panel
├── Core_Module/                       # Site settings, contact, newsletter, about, team
├── Contact_Module/                    # Legacy contact (superseded by Core_Module)
├── AboutUs_Module/                    # Legacy about (superseded by Core_Module)
│
├── templates/                         # Shared templates
│   ├── shared/
│   │   ├── base.html                  # Base template (all pages inherit)
│   │   ├── base_minimal.html          # Minimal base (auth pages)
│   │   ├── admin_base.html            # Admin panel base
│   │   ├── navbar_modern.html         # Navigation bar
│   │   ├── mobile_menu.html           # Mobile menu
│   │   ├── footer.html                # Footer
│   │   ├── style.html                 # Global CSS includes
│   │   └── script.html                # Global JS includes
│   └── robots.txt
│
├── static/
│   ├── assets/css/                    # Global styles (variables, base, components, responsive)
│   ├── assets/js/                     # Global scripts (main, navigation, scroll-reveal)
│   ├── assets/fonts/                  # Persian fonts + icon fonts
│   ├── assets/images/                 # Site images
│   ├── assets/vendor/                 # Third-party libraries
│   ├── css/                           # Module-specific CSS
│   └── js/                            # Module-specific JS
│
└── media/                             # User uploads (posts, avatars, categories)
```

---

## 3. Django Settings (`Ario_Blog/settings.py`)

### Key Configuration

```python
DJANGO_SETTINGS_MODULE = 'Ario_Blog.settings'
INSTALLED_APPS = [
    # Django built-ins
    'django.contrib.sitemaps',
    'ckeditor', 'ckeditor_uploader',
    # Project modules
    'Home_Module', 'Category_Module', 'Accounts_Module',
    'Blog_Module', 'Core_Module', 'Contact_Module', 'AboutUs_Module',
]
```

### Context Processors (global template variables)

| Processor | Variable | Description |
|-----------|----------|-------------|
| `Category_Module.context_processors.navbar_categories` | `navbar_categories` | Top-level active categories (cached 5min) |
| `Accounts_Module.context_processors.user_context` | `is_authenticated`, `current_user` | Auth state |
| `Accounts_Module.context_processors.admin_notifications` | `pending_comments_count`, `unread_messages_count` | Staff-only badge counts |
| `Core_Module.context_processors.site_settings` | `site_settings`, `newsletter_form` | Singleton site config (cached 5min) |

### Security Settings

- `SESSION_COOKIE_HTTPONLY = True`
- `CSRF_COOKIE_HTTPONLY = True`
- `SECURE_CONTENT_TYPE_NOSNIFF = True`
- `X_FRAME_OPTIONS = 'DENY'`
- Max upload: 5 MB

### Caching

Local memory cache (`LocMemCache`) for navbar categories and site settings.

### Custom Error Handlers

- `handler404` → `Core_Module.views.handler404`
- `handler500` → `Core_Module.views.handler500`
- `handler403` → `Core_Module.views.handler403`

---

## 4. URL Routing

### Root (`Ario_Blog/urls.py`)

| Pattern | Target | Name |
|---------|--------|------|
| `django-admin/` | Django admin | — |
| `ckeditor/` | CKEditor upload | — |
| `sitemap.xml` | Auto sitemap | — |
| `robots.txt` | Static template | — |
| `/` | `Home_Module.urls` | `home` |
| `/` | `Category_Module.urls` | — |
| `/` | `Accounts_Module.urls` | — |
| `/` | `Blog_Module.urls` | — |
| `/` | `Core_Module.urls` | — |

### Module URL Patterns

#### Home_Module
| URL | View | Name |
|-----|------|------|
| `/` | `home` | `Home_Module:home` |

#### Blog_Module (`app_name = 'Blog_Module'`)
| URL | View | Name |
|-----|------|------|
| `/blog/` | `blog_list` | `blog_list` |
| `/post/<slug>/` | `post_detail` | `post_detail` |
| `/post/<slug>/comment/` | `add_comment` | `add_comment` |
| `/search/` | `search_results` | `search` |

#### Category_Module (`app_name = 'Category_Module'`)
| URL | View | Name |
|-----|------|------|
| `/categories/` | `category_list` | `category_list` |
| `/category/<slug>/` | `category_detail` | `category_detail` |

#### Accounts_Module (`app_name = 'Accounts_Module'`)
| URL | View | Name |
|-----|------|------|
| `/login/` | `login_view` | `login` |
| `/register/` | `register_view` | `register` |
| `/logout/` | `logout_view` | `logout` |
| `/dashboard/` | `dashboard` | `dashboard` |
| `/dashboard/edit/` | `edit_profile` | `edit_profile` |
| `/dashboard/change-password/` | `change_password` | `change_password` |
| `/password-reset/` | `CustomPasswordResetView` | `password_reset` |
| `/password-reset/done/` | `CustomPasswordResetDoneView` | `password_reset_done` |
| `/password-reset/<uidb64>/<token>/` | `CustomPasswordResetConfirmView` | `password_reset_confirm` |
| `/password-reset/complete/` | `CustomPasswordResetCompleteView` | `password_reset_complete` |

**Admin Panel (staff-only):**
| URL | View | Name |
|-----|------|------|
| `/admin/` | `admin_dashboard` | `admin_dashboard` |
| `/admin/posts/` | `admin_posts` | `admin_posts` |
| `/admin/posts/create/` | `admin_post_create` | `admin_post_create` |
| `/admin/posts/<pk>/edit/` | `admin_post_edit` | `admin_post_edit` |
| `/admin/posts/<pk>/delete/` | `admin_post_delete` | `admin_post_delete` |
| `/admin/comments/` | `admin_comments` | `admin_comments` |
| `/admin/comments/<pk>/approve/` | `admin_comment_approve` | `admin_comment_approve` |
| `/admin/comments/<pk>/delete/` | `admin_comment_delete` | `admin_comment_delete` |
| `/admin/categories/` | `admin_categories` | `admin_categories` |
| `/admin/categories/create/` | `admin_category_create` | `admin_category_create` |
| `/admin/categories/<pk>/edit/` | `admin_category_edit` | `admin_category_edit` |
| `/admin/categories/<pk>/delete/` | `admin_category_delete` | `admin_category_delete` |
| `/admin/users/` | `admin_users` | `admin_users` |
| `/admin/messages/` | `admin_messages` | `admin_messages` |
| `/admin/messages/<pk>/` | `admin_message_detail` | `admin_message_detail` |
| `/admin/messages/<pk>/delete/` | `admin_message_delete` | `admin_message_delete` |
| `/admin/media/` | `admin_media` | `admin_media` |
| `/admin/settings/` | `admin_settings` | `admin_settings` |

#### Core_Module (`app_name = 'Core_Module'`)
| URL | View | Name |
|-----|------|------|
| `/contact/` | `contact_page` | `contact` |
| `/contact/submit/` | `contact_submit` | `contact_submit` |
| `/about/` | `about_page` | `about` |
| `/newsletter/subscribe/` | `newsletter_subscribe` | `newsletter_subscribe` |

---

## 5. Data Models

### Blog_Module

#### `Tag`
| Field | Type | Attributes |
|-------|------|-----------|
| `title` | CharField(100) | unique |
| `slug` | SlugField(100) | unique, allow_unicode, auto-generated |

#### `Post`
| Field | Type | Attributes |
|-------|------|-----------|
| `title` | CharField(300) | |
| `slug` | SlugField(300) | unique, allow_unicode, auto-generated |
| `author` | ForeignKey(User) | CASCADE, `related_name='blog_posts'` |
| `category` | ForeignKey(Category) | SET_NULL, null |
| `tags` | ManyToManyField(Tag) | blank |
| `excerpt` | TextField(500) | blank |
| `content` | TextField | CKEditor |
| `cover_image` | ImageField | `posts/covers/`, auto-compressed |
| `status` | CharField(10) | choices: `draft`, `published` |
| `read_time` | PositiveIntegerField | default=5 |
| `views_count` | PositiveIntegerField | default=0, auto-incremented on view |
| `is_featured` | BooleanField | default=False |
| `created_at` | DateTimeField | auto_now_add |
| `updated_at` | DateTimeField | auto_now |

**Indexes:** `(status, created_at)`, `(status, category)`, `(status, views_count)`

**DB Table:** `category_module_post` (legacy naming)

#### `Comment`
| Field | Type | Attributes |
|-------|------|-----------|
| `post` | ForeignKey(Post) | CASCADE |
| `parent` | ForeignKey(self) | CASCADE, null (for nested replies) |
| `user` | ForeignKey(User) | SET_NULL, null |
| `name` | CharField(100) | |
| `email` | EmailField | |
| `body` | TextField(5000) | |
| `is_approved` | BooleanField | default=False |
| `created_at` | DateTimeField | auto_now_add |

**Indexes:** `(is_approved, post)`, `(post, parent, is_approved)`

### Category_Module

#### `Category`
| Field | Type | Attributes |
|-------|------|-----------|
| `title` | CharField(200) | |
| `slug` | SlugField(200) | unique, allow_unicode, auto-generated |
| `description` | TextField | blank |
| `icon` | CharField(50) | default='bx-folder' (Boxicons class) |
| `image` | ImageField | `categories/`, auto-compressed |
| `parent` | ForeignKey(self) | CASCADE, null (hierarchical) |
| `is_active` | BooleanField | default=True |
| `ordering` | PositiveIntegerField | default=0 |
| `created_at` | DateTimeField | auto_now_add |

**Indexes:** `(is_active, ordering)`, `(is_active, parent)`

### Accounts_Module

#### `UserProfile` (OneToOne with User)
| Field | Type | Attributes |
|-------|------|-----------|
| `user` | OneToOneField(User) | CASCADE |
| `avatar` | ImageField | `avatars/`, auto-compressed |
| `phone` | CharField(15) | blank |
| `bio` | TextField(500) | blank |
| `created_at` | DateTimeField | auto_now_add |

**Auto-created** via `post_save` signal on User creation.

### Core_Module

#### `SiteSettings` (Singleton, pk=1)
| Field | Type | Default |
|-------|------|---------|
| `site_name` | CharField(100) | 'آریو بلاگ' |
| `site_description` | TextField | 'مجله آنلاین فارسی' |
| `logo_text` | CharField(50) | 'آریو بلاگ' |
| `hero_image` | ImageField | `settings/` |
| `about_title` / `about_text` | | 'داستان ما' |
| `mission_title` / `mission_text` | | 'ماموریت ما' |
| `stat_posts/readers/years/authors` | CharField(20) | Persian numerals |
| `email` / `phone` / `address` / `working_hours` | | Contact info |
| `social_twitter/instagram/telegram/linkedin/github` | URLField | blank |
| `footer_text` / `copyright_text` | | Footer content |

**Access:** `SiteSettings.load()` — singleton pattern via `get_or_create(pk=1)`

#### `TeamMember`
| Field | Type |
|-------|------|
| `name` | CharField(100) |
| `role` | CharField(100) |
| `bio` | TextField |
| `avatar` | ImageField (`team/`) |
| `ordering` | PositiveIntegerField |

#### `Newsletter`
| Field | Type |
|-------|------|
| `email` | EmailField (unique) |
| `is_active` | BooleanField |
| `created_at` | DateTimeField |

#### `ContactMessage`
| Field | Type |
|-------|------|
| `name` | CharField(100) |
| `email` | EmailField |
| `subject` | CharField(200) |
| `message` | TextField |
| `is_read` | BooleanField |
| `created_at` | DateTimeField |

---

## 6. Forms

### Blog_Module (`Blog_Module/forms.py`)

- **`CommentForm`** — ModelForm for Comment (fields: name, email, body). Name/email are optional (auto-filled for authenticated users).

### Accounts_Module (`Accounts_Module/forms.py`)

- **`LoginForm`** — extends `AuthenticationForm` with remember_me checkbox
- **`RegisterForm`** — ModelForm for User with full_name, email, password, password_confirm, terms. Username = email.
- **`UserProfileForm`** — ModelForm for UserProfile + User first_name/last_name/email
- **`CustomPasswordResetForm`** — extends `PasswordResetForm`
- **`CustomSetPasswordForm`** — extends `SetPasswordForm`
- **`CustomPasswordChangeForm`** — extends `PasswordChangeForm`

### Accounts_Module (`Accounts_Module/admin_forms.py`)

- **`AdminPostForm`** — ModelForm for Post with CKEditor widget for content
- **`AdminCategoryForm`** — ModelForm for Category
- **`AdminSettingsForm`** — ModelForm for SiteSettings (all fields)

---

## 7. Key Patterns & Conventions

### Template Inheritance

All public pages extend `shared/base.html`:
```html
{% extends 'shared/base.html' %}
{% load static %}
{% block title %}...{% endblock %}
{% block extra_css %}...{% endblock %}
{% block content %}...{% endblock %}
{% block extra_js %}...{% endblock %}
```

Available blocks: `title`, `keywords`, `meta_description`, `extra_head`, `extra_css`, `content`, `extra_js`

Admin pages extend `shared/admin_base.html`.

### Image Compression

All image uploads go through `Core_Module.image_utils.compress_image()`:
- Converts RGBA/LA/P to RGB
- Resizes with `Image.LANCZOS` if exceeds max dimensions
- Saves as JPEG with quality=85
- Used in: Post.cover_image, Category.image, UserProfile.avatar, SiteSettings.hero_image, TeamMember.avatar

### URL Namespacing

All modules use `app_name` for namespacing. Always use `reverse('ModuleName:view_name')` or `{% url 'ModuleName:view_name' %}`.

### Staff Guard Pattern

Admin views use this pattern:
```python
@login_required
def admin_view(request):
    if not request.user.is_staff:
        return redirect('Home_Module:home')
    # ...
```

Or the helper: `_staff_required(request)` returns `True`/`False`.

### Caching Strategy

- `navbar_categories`: 5-minute cache in `Category_Module.context_processors`
- `site_settings`: 5-minute cache in `Core_Module.context_processors`, invalidated on admin settings save

### Comment System

- Nested: `parent` ForeignKey for reply threading
- Moderated: `is_approved=False` by default
- Anonymous: allows name/email for non-authenticated users
- Auto-fill: name/email from authenticated user profile

### Search

Full-text search across Post `title`, `content`, `excerpt` using Django's `__icontains` lookups with `Q` objects.

### SEO

- `PostSitemap` — weekly, priority 0.8
- `CategorySitemap` — monthly, priority 0.6
- `robots.txt` served as template
- Slug auto-generation via `slugify(title, allow_unicode=True)`

---

## 8. Admin Panel (Custom)

The project has a **custom admin panel** at `/admin/` (separate from Django's `/django-admin/`). It's built into `Accounts_Module` and provides:

- **Dashboard** — stats, recent activity, popular posts, pending items
- **Post CRUD** — create/edit/delete with CKEditor
- **Category CRUD** — with hierarchy support
- **Comment Management** — approve/delete with bulk actions
- **User Management** — list all users
- **Message Management** — read/delete contact messages
- **Site Settings** — edit all SiteSettings fields
- **Media** — media management page

All admin views require `is_staff=True` and use the `admin_base.html` template.

---

## 9. Template Tags

| Module | File | Usage |
|--------|------|-------|
| Category_Module | `templatetags/persian_date_tags.py` | `{% load persian_date_tags %}` |

---

## 10. Django Admin Configuration

| Model | Admin Class | Key Features |
|-------|------------|--------------|
| `User` | `CustomUserAdmin` | UserProfile inline, extended list_display |
| `Tag` | `TagAdmin` | prepopulated slug |
| `Post` | `PostAdmin` | CKEditor widget, list_editable (status, featured), date_hierarchy |
| `Comment` | `CommentAdmin` | list_editable (is_approved), bulk approve action |
| `Category` | `CategoryAdmin` | prepopulated slug, list_editable (active, ordering), post count annotation |
| `SiteSettings` | `SiteSettingsAdmin` | singleton (no add/delete) |
| `TeamMember` | `TeamMemberAdmin` | list_editable ordering |
| `Newsletter` | `NewsletterAdmin` | list_editable is_active |
| `ContactMessage` | `ContactMessageAdmin` | readonly fields, list_editable is_read |

---

## 11. Development Commands

```bash
# Run development server
python manage.py runserver

# Create/apply migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic

# Django shell
python manage.py shell
```

---

## 12. Important Notes for Development

### Module Dependency Graph

```
Core_Module (base — no project dependencies)
    ↑
Category_Module → Core_Module (image_utils)
    ↑
Blog_Module → Category_Module, Core_Module
    ↑
Accounts_Module → Blog_Module, Category_Module, Core_Module (admin views import from all)
    ↑
Home_Module → Blog_Module, Category_Module
```

### Legacy Modules

`Contact_Module` and `AboutUs_Module` are **legacy** — their functionality has been moved to `Core_Module`. They are still in `INSTALLED_APPS` but have no active URL routes.

### DB Table Naming

Some tables use legacy `category_module_*` prefix (Post, Comment, Tag) due to historical migration. New models should use the correct module prefix.

### CKEditor Integration

- Upload path: `media/uploads/`
- Config: full toolbar, RTL, FA language, code snippets
- Used in: Post admin form (both Django admin and custom admin panel)

### Form CSS Classes

All custom forms use `form-input` CSS class. Checkboxes use `custom-checkbox`. LTR fields (email, URLs) use `dir='ltr'`.

### Pagination

Standard pattern across the project:
```python
paginator = Paginator(queryset, per_page)  # typically 6 or 20
page = request.GET.get('page')
result = paginator.get_page(page)
```

---

## 13. File Reference Quick Index

| File | Purpose |
|------|---------|
| `Ario_Blog/settings.py` | All Django settings |
| `Ario_Blog/urls.py` | Root URL config |
| `Blog_Module/models.py` | Post, Comment, Tag |
| `Blog_Module/views.py` | Blog list, detail, comment, search |
| `Blog_Module/forms.py` | CommentForm |
| `Blog_Module/sitemaps.py` | PostSitemap, CategorySitemap |
| `Category_Module/models.py` | Category (hierarchical) |
| `Category_Module/views.py` | Category list/detail |
| `Category_Module/context_processors.py` | navbar_categories |
| `Accounts_Module/models.py` | UserProfile + signal |
| `Accounts_Module/views.py` | Auth + full admin panel |
| `Accounts_Module/forms.py` | All auth forms |
| `Accounts_Module/admin_forms.py` | Admin Post/Category/Settings forms |
| `Accounts_Module/context_processors.py` | user_context, admin_notifications |
| `Core_Module/models.py` | SiteSettings, TeamMember, Newsletter, ContactMessage |
| `Core_Module/views.py` | Contact, about, newsletter, error handlers |
| `Core_Module/context_processors.py` | site_settings |
| `Core_Module/image_utils.py` | compress_image utility |
| `templates/shared/base.html` | Base template |
| `templates/shared/admin_base.html` | Admin base template |
