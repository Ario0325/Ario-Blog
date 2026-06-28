---
name: django-project-architect
description: Master reference for designing, securing, and shipping Django web applications end-to-end — covers modular app architecture, database/ORM conventions, authentication & OTP flows, security hardening, SEO, caching, RTL/Persian localization, webhook/n8n integrations, admin panels, testing, local dev setup, and production deployment. Use this skill for ANY Django project — blogs, e-commerce platforms, content/CMS sites, dashboards, custom admin panels, or general-purpose Django apps — even if the user doesn't explicitly say "security" or "SEO." Trigger this skill whenever the task involves: starting a new Django project, designing models/database schema, building authentication (login/OTP/password-reset), reviewing or hardening security, implementing SEO (sitemap/meta/JSON-LD), building a custom admin panel, integrating webhooks/automation (n8n, Cloudflare Workers), setting up caching, writing tests, running the project locally, or preparing a Django app for deployment. Especially relevant for Persian/RTL-language projects, but every section applies to Django projects in any language.
---

# Django Project Architect

> A single, opinionated, production-grade playbook for building Django applications correctly the first time — architecture, data, security, SEO, performance, and deployment all in one place.

This skill encodes patterns proven across multiple real shipped Django projects (Persian-language blogs, e-commerce platforms, content sites) — including the mistakes found in their security/SEO audits — so they aren't repeated. Apply it to **any** Django project, not just Persian/RTL ones; treat the RTL/Persian sections as optional add-ons.

## Table of Contents

1. [Core Philosophy](#1-core-philosophy)
2. [Tech Stack Decision Matrix](#2-tech-stack-decision-matrix)
3. [Project & App Architecture](#3-project--app-architecture)
4. [Settings & Environment Configuration](#4-settings--environment-configuration)
5. [Database Design & ORM Conventions](#5-database-design--orm-conventions)
6. [Authentication, Sessions & OTP Systems](#6-authentication-sessions--otp-systems)
7. [Security Hardening — Full Checklist](#7-security-hardening--full-checklist)
8. [SEO Implementation](#8-seo-implementation)
9. [Frontend, Templates & RTL/Persian Localization](#9-frontend-templates--rtlpersian-localization)
10. [Caching & Performance](#10-caching--performance)
11. [Webhooks, Background Jobs & Third-Party Integrations](#11-webhooks-background-jobs--third-party-integrations)
12. [Image & File Upload Handling](#12-image--file-upload-handling)
13. [Admin Panel Strategy](#13-admin-panel-strategy)
14. [Testing Strategy](#14-testing-strategy)
15. [Local Development Workflow](#15-local-development-workflow)
16. [Deployment & Production](#16-deployment--production)
17. [Logging & Monitoring](#17-logging--monitoring)
18. [Common Task Recipes](#18-common-task-recipes)
19. [Troubleshooting Guide](#19-troubleshooting-guide)
20. [Master Pre-Launch Checklist](#20-master-pre-launch-checklist)

---

## 1. Core Philosophy

- **Boring technology wins.** Django's batteries (ORM, forms, sessions, admin, sitemaps) solve 95% of what a content/commerce site needs. Reach for a third-party package only when the built-in tool is genuinely insufficient.
- **Modular apps, not a monolith.** Split the project into small Django apps by *domain*, not by layer. Each app owns its models, views, forms, templates, urls, and admin registration.
- **Secrets never touch source control.** Every credential, token, and key lives in environment variables — no exceptions, no "just for now."
- **Security and SEO are not an afterthought phase.** Bake them into the first commit of every new feature, not a cleanup pass at the end (the audits below exist because that pass got skipped).
- **Unicode-first.** Assume non-Latin content (Persian, Arabic, etc.) everywhere: slugs, validators, fonts, and string lengths must not assume ASCII.
- **Minimal code, no premature abstraction.** Don't add defensive handling for scenarios that can't occur. Don't introduce a service/manager class until there are ≥2 real call sites that need it.

---

## 2. Tech Stack Decision Matrix

| Concern | Default choice | When to deviate |
|---|---|---|
| Database | **PostgreSQL** for anything with concurrent writes (orders, payments, comments at scale) | SQLite3 is fine for a low-traffic blog, an internal tool, or local development — but never for production e-commerce/concurrent writes (see §5) |
| Rich text | `django-ckeditor` (simple, file-upload support) | `django-prose-mirror` or a JS-based editor (TipTap) if you need a modern block editor |
| Date handling (Persian) | `jdatetime` + `django-jalali` | Skip entirely for non-Persian-calendar projects |
| Image processing | `Pillow` | — |
| Async tasks (email, webhooks, reports) | Synchronous calls inline for low volume; `Celery` + Redis/RabbitMQ once volume or latency requirements grow | Don't introduce Celery for a single email send on registration — that's premature infra |
| Rate limiting | `django-ratelimit` | Custom cache-based limiter only if you need cross-cutting logic ratelimit can't express |
| Env management | `python-decouple` or `django-environ` | — |
| Static/PWA | Plain `Service Worker` + `manifest.json` for installable sites | Skip PWA entirely for admin-only/internal tools |
| Hosting | Any WSGI/ASGI host (Railway, Render, VPS+Gunicorn+Nginx, PythonAnywhere for low-traffic/free-tier) | Free-tier PaaS (PythonAnywhere free) cannot make outbound HTTPS calls to arbitrary hosts — route through a Cloudflare Worker proxy if you're stuck on it (see §11) |
| API layer | Plain Django views returning `JsonResponse` for a handful of endpoints | `django-rest-framework` once you have >5-10 endpoints, need serializer validation, pagination, or auth classes |

**Rule of thumb:** start with the simplest tool in this table. Upgrade only when you hit its real limit, not its imagined one.

---

## 3. Project & App Architecture

### 3.1 Recommended Layout

```
project_root/
├── manage.py
├── .env                        # gitignored — real secrets
├── .env.example                # tracked — keys only, NO real values
├── requirements.txt
├── <ProjectName>/              # project config package
│   ├── settings/
│   │   ├── base.py             # shared settings
│   │   ├── dev.py               # DEBUG=True, console email, etc.
│   │   └── prod.py              # DEBUG=False, security headers, real backends
│   ├── urls.py
│   ├── wsgi.py / asgi.py
│
├── Core_Module/                # SiteSettings singleton, error handlers, shared utils
├── Accounts_Module/            # Auth, OTP, profile, password reset
├── <Domain>_Module/            # e.g. Blog_Module, Products_Module — the actual product
├── Category_Module/            # Taxonomy, if applicable
├── Contact_Module/             # Contact form + contact info CMS
│
├── templates/
│   └── shared/
│       ├── base.html
│       ├── admin_base.html
│       ├── navbar.html
│       ├── footer.html
│       └── _pagination.html
├── static/
│   ├── css/  ├── js/  ├── fonts/  └── images/
└── media/                      # user uploads — gitignored
```

### 3.2 Module Design Rules

- **One app = one bounded domain.** `Accounts_Module` never imports models from `Products_Module` directly into its own models — cross-app relations are fine via `ForeignKey`, but business logic stays in the owning app.
- **Always set `app_name`** in every app's `urls.py` and always reverse with `{% url 'AppName:view_name' %}` / `reverse('AppName:view_name')`. Never rely on unnamespaced URLs — this causes silent collisions as the project grows.
- **Singletons for site-wide config.** Any "one row of settings" data (site name, social links, footer text, contact info) should be a single-row model with a `load()` classmethod:

```python
class SiteSetting(models.Model):
    site_name = models.CharField(max_length=100)
    # ...

    class Meta:
        verbose_name = "تنظیمات سایت"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
```
  Expose it everywhere via a context processor (see §9.3), never re-query it inside individual views.

- **Dependency direction should be acyclic and shallow.** Draw the dependency graph before writing code:
  `Core_Module → Category_Module → <Domain>_Module → Accounts_Module → Home_Module`
  If two apps need each other's models, that's a sign one of them should be split or merged.
- **Don't keep "legacy" apps in `INSTALLED_APPS` with dead URL routes.** If functionality moved, finish the migration: move the models too (with a data migration), then delete the old app. Half-migrated legacy apps are a recurring source of confusion in inherited codebases — don't let it happen to yours.

---

## 4. Settings & Environment Configuration

### 4.1 Split settings, not `if DEBUG` everywhere

Use `base.py` / `dev.py` / `prod.py` (or a single `settings.py` with `decouple.config()` calls — both are fine, just be consistent). Never hardcode a secret as the *fallback* value of `config("SECRET", default="...")` for production-only settings — fail loudly instead:

```python
from decouple import config

DEBUG = config("DEBUG", default=False, cast=bool)
SECRET_KEY = config("SECRET_KEY") if not DEBUG else config(
    "SECRET_KEY", default="dev-only-insecure-key-do-not-use-in-prod"
)
ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="localhost,127.0.0.1").split(",")
```

If `SECRET_KEY` (or any prod-required secret) is missing in production, the app should crash on boot — not silently run with a known/default value.

### 4.2 `.env` / `.env.example` Rules

- `.env` is **always** gitignored.
- `.env.example` is tracked and contains **keys with placeholder values only** (`N8N_WEBHOOK_SECRET=changeme`), never the real secret, even temporarily. Committing a real secret "just in the example file" is a recurring critical-severity finding — treat the example file with the same care as the real one.
- Required variables at minimum:

```
DEBUG=False
SECRET_KEY=
ALLOWED_HOSTS=example.com,www.example.com
DATABASE_URL=                      # if using Postgres
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
WEBHOOK_SECRET=
CSRF_TRUSTED_ORIGINS=https://example.com
```

### 4.3 Settings That Must Be Explicit

```python
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024   # 10MB — set this explicitly
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024
FILE_UPLOAD_PERMISSIONS = 0o644

# Production-only (wrap in `if not DEBUG:`):
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
```

---

## 5. Database Design & ORM Conventions

### 5.1 Choosing the Database

| Scenario | Use |
|---|---|
| Local dev, prototyping, low-traffic blog (<a few thousand visits/day, no concurrent writes) | SQLite3 |
| E-commerce, anything with payments/inventory/concurrent order writes, multi-process deployment (gunicorn workers >1) | **PostgreSQL** — SQLite locks the whole database file on write and cannot safely handle concurrent writers across multiple processes |
| Need full-text search at scale | PostgreSQL (`SearchVector`) or a dedicated search engine (Meilisearch/Elasticsearch) — Django's `__icontains` is fine up to tens of thousands of rows |

If a project shipped on SQLite and later needs concurrency, plan a Postgres migration (`pg_loader`/`dumpdata`+`loaddata`) before traffic — don't wait for lock errors in production to force it.

### 5.2 Model Conventions

- **Unicode slugs always:** `models.SlugField(max_length=255, unique=True, allow_unicode=True)` and generate with `slugify(title, allow_unicode=True)`. Forgetting `allow_unicode=True` silently mangles Persian/Arabic/etc. titles into empty slugs.
- **Verbose names for every field**, in the project's primary language, for a usable Django admin:
  ```python
  title = models.CharField(max_length=300, verbose_name="عنوان")
  ```
- **Indexes on every field used in `filter()`/`order_by()` in a hot path.** At minimum:
  ```python
  class Meta:
      indexes = [
          models.Index(fields=["status", "-published_at"]),
          models.Index(fields=["status", "category"]),
      ]
  ```
- **Custom managers for the "public" queryset**, never repeat `.filter(status="published")` across every view:
  ```python
  class PublishedManager(models.Manager):
      def get_queryset(self):
          return super().get_queryset().filter(status="published")

  class Post(models.Model):
      objects = models.Manager()
      published = PublishedManager()
  ```
- **Atomic counters, never read-then-write:**
  ```python
  Post.objects.filter(pk=post.pk).update(views=F("views") + 1)
  ```
- **`select_for_update()` for anything touching stock/inventory/balances** inside a transaction, to prevent race conditions on concurrent checkouts:
  ```python
  with transaction.atomic():
      product = Product.objects.select_for_update().get(pk=pk)
      if product.stock < quantity:
          raise InsufficientStock
      product.stock = F("stock") - quantity
      product.save()
  ```
- **Numeric fields that represent quantities need validators**, not just a default:
  ```python
  stock = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0)])
  ```
- **`on_delete` is a deliberate choice, not a default you forgot to set:**
  - `PROTECT` for parent records that shouldn't disappear silently while children exist (e.g. a `Category` with live `Product`s).
  - `SET_NULL` (with `null=True`) when the child should survive the parent's deletion (e.g. keep an `Order` after the placing `User` is deleted).
  - `CASCADE` only when the child genuinely has no meaning without the parent (e.g. `OrderItem` without `Order`).
- **`select_related()` for FK/O2O, `prefetch_related()` for M2M/reverse-FK** on every list/detail view that touches related objects — N+1 queries are the single most common Django performance bug:
  ```python
  Post.published.select_related("author", "category").prefetch_related("tags", "comments")
  ```
- **`auto_now_add` for creation timestamps, never `default=timezone.now`** — the latter is evaluated once at import/migration time in some misuse patterns and is easy to get subtly wrong; `auto_now_add=True` is unambiguous.
- **`unique_together` / `UniqueConstraint`** for natural composite keys (e.g. one `CartItem` per `(user, product)`, one `ProductSize` per `(product, size)`).
- **Always generate a migration with every model change** — `makemigrations` then `migrate`, committed together with the code change, never as an afterthought batch.

---

## 6. Authentication, Sessions & OTP Systems

### 6.1 OTP-Based Registration / Password Reset (the proven pattern)

```
User submits form → inactive User created (is_active=False) →
OTP generated (secrets, NOT random) → sent via email/webhook →
User submits code → hmac.compare_digest() timing-safe check →
On success: activate user, cycle session key, invalidate all prior OTPs for that email+purpose
```

Reference implementation:

```python
import secrets, hmac
from django.utils import timezone
from datetime import timedelta

class EmailOTP(models.Model):
    email = models.EmailField(db_index=True)
    code = models.CharField(max_length=6)
    purpose = models.CharField(max_length=20)  # "register" | "password_reset"
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    @classmethod
    def create_otp(cls, email, purpose):
        cls.objects.filter(email=email, purpose=purpose, is_used=False).update(is_used=True)
        code = "".join(secrets.choice("0123456789") for _ in range(6))
        return cls.objects.create(
            email=email, code=code, purpose=purpose,
            expires_at=timezone.now() + timedelta(minutes=15),
        )

    def verify(self, submitted_code):
        if self.is_used or timezone.now() > self.expires_at:
            return False
        if not hmac.compare_digest(self.code, submitted_code):
            return False
        self.is_used = True
        self.save(update_fields=["is_used"])
        return True
```

Rules:
- **Generate codes with `secrets`, never `random`.** `random` is not cryptographically secure.
- **Compare codes with `hmac.compare_digest()`, never `==`.** A plain string comparison leaks timing information about how many leading characters matched.
- **Invalidate all previous unused OTPs** for the same `email + purpose` whenever a new one is created — prevents an old leaked code from still being valid.
- **Set a short expiry** (10–15 minutes) and enforce it server-side on every verify, not just at creation.
- **Rate-limit OTP verification and resend endpoints** (`django-ratelimit`) — a bare "enter 6-digit code" endpoint without rate limiting is brute-forceable in seconds otherwise:
  ```python
  from django_ratelimit.decorators import ratelimit

  @ratelimit(key="ip", rate="5/m", block=True)
  def verify_otp(request): ...
  ```
- **Clear or hash the code after use** — don't leave a spent plaintext OTP sitting in the row indefinitely; either delete the row, blank the `code` field, or hash it at creation and compare hashes.
- **Cycle the session key on login AND on OTP verification** (`request.session.cycle_key()`) to prevent session fixation.

### 6.2 Login Backend — Timing-Safe, Email-or-Username

```python
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.hashers import check_password

class EmailOrUsernameBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        user = User.objects.filter(
            Q(username__iexact=username) | Q(email__iexact=username)
        ).first()
        if user is None:
            # Run a dummy hash check anyway so response timing doesn't reveal
            # whether the account exists.
            check_password(password, make_password(None))
            return None
        if check_password(password, user.password) and self.user_can_authenticate(user):
            return user
```

### 6.3 Password Policy

Use Django's built-in `AUTH_PASSWORD_VALIDATORS` (min length, common-password check, numeric-only check, user-attribute similarity) at minimum. Always call `update_session_auth_hash(request, user)` after any in-session password change so the user isn't logged out by their own action.

### 6.4 Production Password Hashing

```python
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]
```
Argon2 first (requires `pip install argon2-cffi`) — it's the current recommended default for new projects.

---

## 7. Security Hardening — Full Checklist

This list is compiled from real findings across multiple project security audits. Treat every row as something to actively verify, not assume.

### 7.1 Critical — Never Ship These

| ✗ Anti-pattern | ✓ Do instead |
|---|---|
| Hardcoded password/API key/secret anywhere in `settings.py` | Load from environment via `decouple`/`django-environ`, fail loudly if missing in prod |
| Real secret values committed in `.env.example` | Placeholder values only, e.g. `KEY=changeme` |
| `@csrf_exempt` on any user-facing/browser-submitted view | Reserve `csrf_exempt` exclusively for server-to-server API endpoints authenticated by a separate secret (Basic Auth/HMAC header), never for forms a browser submits |
| Raw SQL string interpolation, `.extra()`, `cursor.execute()` with f-strings | Stay in the ORM; if raw SQL is unavoidable, use parameterized queries only |
| Storing OTP/reset codes in plaintext indefinitely | Expire fast, invalidate on use, ideally hash at rest |

### 7.2 High Priority

- **CSP**: configure `Content-Security-Policy` and never use `unsafe-inline`/`unsafe-eval` in production — both defeat the purpose of CSP. Use nonces or hashes for any inline script that's unavoidable.
- **Open CORS (`Access-Control-Allow-Origin: *`)** on any proxy/worker/API that touches authenticated data — restrict to known origins in production.
- **Rate limit every public POST endpoint** that's expensive or abusable: login, OTP verify/resend, password reset, checkout, contact form, reviews. A typical baseline:

  | Endpoint | Limit |
  |---|---|
  | Login | 5/min per IP |
  | OTP resend | 3/min per IP |
  | OTP verify | 5/min per IP (often missed — verify needs its own limit, not just resend) |
  | Password reset request | 3/min per IP |
  | Contact form | 5/min per IP, 10/day per email |
  | Checkout | 5/min per user |

- **File upload extension whitelist** on every `ImageField`/`FileField`, not just "Pillow will fail on bad files" — validate explicitly (see §12).
- **Never render admin-editable rich text/URLs with `mark_safe()` or `|safe`** unless it has gone through an HTML sanitizer (`bleach`) first. A "trusted" admin account is still a single compromised-credential away from stored XSS otherwise.
- **`X_FRAME_OPTIONS = "DENY"`**, set globally.
- **Cache backend must match deployment topology.** `LocMemCache` is per-process — if you run multiple gunicorn workers, rate-limit counters and "navbar categories" caches will be inconsistent across workers. Use Redis/Memcached once you run more than one worker process.

### 7.3 Medium Priority

- Don't use the default `/admin/` path in production-facing projects with real users — a non-obvious path (`/secure-mgmt-x7/`) meaningfully reduces automated scanning noise (it's not a substitute for auth, but it costs nothing).
- `CSRF_TRUSTED_ORIGINS` should only include `http://` origins when `DEBUG=True`; production must be `https://` only.
- Add database indexes to any FK/status field used in admin `list_filter` or frequent queries that's missing one — silent slow queries compound as data grows.
- Add a `attempts` counter to OTP/login-attempt models so you can lock out after N wrong tries, not just rely on the time-window rate limiter.
- Any webhook receiver (n8n, payment gateway, Cloudflare Worker callback) must validate a shared-secret header (`X-Webhook-Secret`) — don't reuse the *same* secret across unrelated webhooks (auth events vs. order events should have separate secrets so a leak in one doesn't compromise the other).
- Add Subresource Integrity (`integrity="sha384-..."` ) hashes to any third-party CDN `<script>` tag.

### 7.4 What Good Looks Like (verify these are true)

- ✅ `SECRET_KEY` comes from env, with no usable hardcoded fallback in production
- ✅ `DEBUG` defaults to `False`; only ever `True` via explicit local `.env`
- ✅ `ALLOWED_HOSTS` populated from env, not `["*"]`
- ✅ Every `<form method="post">` includes `{% csrf_token %}`
- ✅ Zero `@csrf_exempt` decorators on browser-facing views
- ✅ No raw SQL anywhere (`grep -rn "\.raw(\|cursor()\|\.extra(" .` should return nothing relevant)
- ✅ Every user-specific view checks ownership (`order.user == request.user`), not just `@login_required`
- ✅ Session and CSRF cookies: `HttpOnly`, `SameSite=Lax` minimum, `Secure` in production
- ✅ HSTS configured for production with subdomains + preload
- ✅ Password hashing uses Argon2 in production

---

## 8. SEO Implementation

### 8.1 Sitemaps

```python
# sitemaps.py
from django.contrib.sitemaps import Sitemap

class PostSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return Post.published.all()

    def lastmod(self, obj):
        return obj.updated_at
```
Register every public model with a detail page. Add new static pages (about, contact) to a `StaticSitemap.items()` list — don't forget this step when adding a page, it's the most commonly skipped SEO task.

### 8.2 `robots.txt`

Disallow admin, accounts, cart, and API paths; always include the sitemap URL:
```
User-agent: *
Disallow: /admin/
Disallow: /accounts/
Disallow: /cart/
Disallow: /api/
Sitemap: https://example.com/sitemap.xml
```

### 8.3 Meta Tags — Per-Page, Not Global Defaults

The single most common SEO audit finding across real projects is **the same `<meta description>` on every single page**. Fix it structurally with template blocks so it's impossible to forget:

```html
<!-- base.html -->
<title>{% block title %}{{ site.site_name }}{% endblock %}</title>
<meta name="description" content="{% block description %}{{ site.tagline }}{% endblock %}">
<link rel="canonical" href="{% block canonical %}{{ request.build_absolute_uri }}{% endblock %}">

<meta property="og:site_name" content="{{ site.site_name }}">
<meta property="og:title" content="{% block og_title %}{% endblock %}">
<meta property="og:description" content="{% block og_description %}{% endblock %}">
<meta property="og:image" content="{% block og_image %}{% endblock %}">
<meta property="og:url" content="{{ request.build_absolute_uri }}">
<meta property="og:type" content="{% block og_type %}website{% endblock %}">
```
Every child template **must** override `title` and `description`. Add this to your project conventions/PR checklist so reviewers catch a missing override.

### 8.4 JSON-LD Structured Data

Add `Product`, `Article`, `BreadcrumbList`, and `Organization` schemas where applicable — they're cheap to add and directly drive rich-result eligibility:

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "{{ product.name }}",
  "image": "{{ product.images.first.image.url }}",
  "offers": {
    "@type": "Offer",
    "price": "{{ product.price }}",
    "priceCurrency": "{{ currency_code }}",
    "availability": "{% if product.is_available %}https://schema.org/InStock{% else %}https://schema.org/OutOfStock{% endif %}"
  }
}
</script>
```

### 8.5 SEO Rules Checklist

- [ ] Every model with a public detail page implements `get_absolute_url()`
- [ ] Slugs are unicode-safe (`allow_unicode=True`) and generated from the title, not the ID
- [ ] No query-string-only navigation for primary content (`?page=` for pagination is fine; `?id=123` as the *only* way to reach a product is not)
- [ ] `og:image` set on every shareable detail page
- [ ] Canonical URL present on every page, especially paginated/filtered list views (prevents duplicate-content penalties)
- [ ] Images have meaningful `alt` text
- [ ] Headings (`h1`–`h3`) follow a logical single-`h1`-per-page hierarchy

---

## 9. Frontend, Templates & RTL/Persian Localization

### 9.1 Template Inheritance Pattern

```
base.html
├── auth_base.html       (minimal chrome for login/register)
├── admin_base.html      (sidebar + admin chrome)
└── [module templates]   extend base.html directly
```
Available blocks at minimum: `title`, `description`, `canonical`, `extra_css`, `content`, `extra_js`. Keep shared partials (`navbar.html`, `footer.html`, `_pagination.html`, `_card.html`) in `templates/shared/` and `{% include %}` them — never copy-paste navbar markup per app.

### 9.2 RTL / Persian-Language Projects

If the project targets a Persian (or other RTL-language) audience:

- `<html lang="fa" dir="rtl">` on the base template.
- Use **logical CSS properties** (`margin-inline-start`, `padding-inline-end`, `inset-inline-start`) instead of `margin-left`/`margin-right` — this makes the layout correctly mirror without an LTR override stylesheet.
- Persian font stack: **Vazirmatn** for Persian text; pair with a clean Latin font (e.g. for numbers, brand names) — load via `font-display: swap`.
- Form fields holding Latin content (email, URLs, phone in international format) should be explicitly `dir="ltr"` even inside an RTL page, with a distinguishing class (e.g. `.input.en`).
- Use `jdatetime` + `django-jalali` model fields (`jDateField`) if the business actually needs the Jalali calendar displayed to users; otherwise store `DateTimeField` in UTC and only format for display.
- Unicode slugs (`allow_unicode=True`) are mandatory — without it, Persian/Arabic titles slugify to empty strings or pure-numeric IDs, silently breaking pretty URLs and SEO at once.
- Respect `prefers-reduced-motion` in any scroll/entrance animation CSS.

### 9.3 Context Processors

Use context processors for **read-mostly, global** data only (site settings, nav categories, cart summary) — never for per-request expensive queries. Cache the underlying query (LocMem for single-process, Redis for multi-process) and invalidate on save:

```python
# Core_Module/context_processors.py
from django.core.cache import cache

def site_settings(request):
    settings_obj = cache.get("site_settings")
    if settings_obj is None:
        settings_obj = SiteSetting.load()
        cache.set("site_settings", settings_obj, 300)
    return {"site": settings_obj}
```
Invalidate with `cache.delete("site_settings")` in the model's `save()` or in the admin form's `save_model()`.

### 9.4 Forms & Accessibility

- Consistent CSS classes for form widgets across the whole project (`.input`, `.btn`, `.card`) — define once in a design-tokens stylesheet, never invent new ad-hoc classes per template.
- OTP inputs: `maxlength="6" inputmode="numeric" autocomplete="one-time-code"`.
- Semantic HTML5 (`<main>`, `<nav>`, `<footer>`, `<aside>`, `<figure>`) and ARIA roles on custom interactive widgets (tabs, accordions, mobile drawers) — don't rely on `<div onclick>` soup.

---

## 10. Caching & Performance

| Data | Suggested TTL | Notes |
|---|---|---|
| Site settings singleton | 5 min | Invalidate on admin save |
| Nav/category lists | 5–15 min | Invalidate on category create/edit/delete |
| Homepage "featured"/"trending" blocks | 5–10 min | Fine to be slightly stale |
| Cart summary (count/total) | 1–2 min, or skip caching and just query efficiently — carts are small per-user | — |
| Rate-limit counters | N/A | Must live in a *shared* cache (Redis) across all worker processes, not LocMem |

Other performance basics that are easy to forget and consistently show up in audits:
- Add `loading="lazy"` to every below-the-fold `<img>`.
- Serve minified/bundled CSS/JS in production (`*.min.css`), not the raw dev files.
- Add `defer`/`async` to non-critical `<script>` tags.
- `SESSION_SAVE_EVERY_REQUEST` should be `False` unless you have a specific reason (e.g. sliding-expiration carts) — leaving it `True` by default writes a session row on every single request.

---

## 11. Webhooks, Background Jobs & Third-Party Integrations

### 11.1 The "Free-Tier Hosting Can't Make Outbound Calls" Pattern

Some free hosting tiers (e.g. PythonAnywhere's free plan) restrict outbound HTTPS requests to an allowlist that excludes most automation tools. The proven workaround:

```
Django  ──HTTP POST──>  Cloudflare Worker (free, allowed)  ──>  n8n webhook  ──>  email/Telegram/etc.
```

- The Worker validates a shared secret header before forwarding — it is **not** just a transparent pass-through proxy.
- Restrict the Worker's CORS to your real frontend origin in production (`Access-Control-Allow-Origin: https://example.com`), not `*`.
- The Worker should allowlist specific upstream paths only (`/webhook/auth-event`, `/webhook/order-paid`) — it should not forward arbitrary paths.
- Use a **separate secret per workflow type** (auth vs. order vs. notifications) so a leak in one doesn't expose the others.

If you're not on a restricted free tier, skip the Worker entirely and call the automation tool's webhook directly over HTTPS with `requests`.

### 11.2 Sending Webhook Events from Django

```python
import requests
from django.conf import settings

def send_webhook_event(event_type, payload):
    try:
        requests.post(
            settings.WEBHOOK_URL,
            json={"event": event_type, "data": payload},
            headers={"X-Webhook-Secret": settings.WEBHOOK_SECRET},
            timeout=5,
        )
    except requests.RequestException:
        logger.warning("Webhook delivery failed for %s", event_type, exc_info=True)
```
Never let a webhook failure break the user-facing request — catch and log, don't let `requests.post` raise into the view. For anything where delivery *must* eventually succeed (order confirmation emails), queue a retry via Celery or a periodic management command rather than a fire-and-forget synchronous call.

### 11.3 When to Introduce Celery

Introduce a real task queue (Celery + Redis/RabbitMQ) once you have: emails that must survive a worker restart, scheduled/periodic jobs (cleanup, digest emails), or work heavy enough to block the request-response cycle (report generation, bulk image processing). Don't introduce it for "send one OTP email" — that's fine inline with a short timeout.

---

## 12. Image & File Upload Handling

```python
from PIL import Image
from django.core.exceptions import ValidationError

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
MAX_UPLOAD_MB = 10

def validate_image(file):
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError("فرمت تصویر مجاز نیست.")
    if file.size > MAX_UPLOAD_MB * 1024 * 1024:
        raise ValidationError("حجم تصویر بیش از حد مجاز است.")

def compress_image(image_field, max_size=(1920, 1080), quality=82):
    img = Image.open(image_field)
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGB")
    img.thumbnail(max_size, Image.LANCZOS)
    buffer = BytesIO()
    img.save(buffer, format="JPEG", quality=quality, optimize=True, progressive=True)
    return ContentFile(buffer.getvalue())
```
Apply this validate-then-compress pair to **every** `ImageField` in the project (avatars, covers, product photos, category images, site logo) — call it from `save()` or a `pre_save` signal so it's impossible for a model to skip it. Run it for rich-text editor uploads too (CKEditor's `CKEDITOR_RESTRICT_BY_USER = True`, `CKEDITOR_ALLOW_NONIMAGE_FILES = False`).

---

## 13. Admin Panel Strategy

### 13.1 Django Admin vs. Custom Panel

- **Django admin (`/django-admin/` or a non-default path)** is the right default for anyone comfortable with Django's conventions — customize via `list_display`, `list_editable`, `list_filter`, `prepopulated_fields = {"slug": ("title",)}`, inline formsets, and `actions`.
- **Build a custom panel** only when you need a UI tailored for non-technical staff, a branded look, or workflows the Django admin can't express well (multi-step order processing, a sales dashboard with charts). Gate every view with:

```python
def staff_required(view_func):
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            return redirect("Home_Module:home")
        return view_func(request, *args, **kwargs)
    return wrapper
```

### 13.2 Admin Conventions

- `prepopulated_fields` for slugs wherever the model has a slug.
- `list_editable` for frequently-toggled fields (`is_active`, `status`, `is_featured`) so staff don't need to open every record.
- Bulk actions (`approve_comments`, `mark_as_shipped`) for repetitive moderation tasks.
- `date_hierarchy` on any time-series model (posts, orders) for fast drill-down.
- Singleton models (`SiteSetting`) should disable "add" and "delete" in their `ModelAdmin`:
  ```python
  def has_add_permission(self, request):
      return not SiteSetting.objects.exists()
  def has_delete_permission(self, request, obj=None):
      return False
  ```

---

## 14. Testing Strategy

- Use Django's built-in `TestCase` (or `pytest-django` if the team prefers pytest style) — both are fine, pick one and be consistent.
- **Prioritize tests for**: money/inventory logic (discount codes, stock decrement, order totals), auth/OTP flows, and anything a security audit would flag if it silently broke (permission checks, rate limits).
- Structure: one test file per model/feature under `<App>/tests/test_<feature>.py`, grouped into classes by scenario (`...ModelTests`, `...FlowTests`, `...AdminTests`).
- Run with `python manage.py test` or `python manage.py test <AppName>` for a fast subset during development.
- A good minimum bar before shipping checkout/discount/payment logic: cover normal path, expired/invalid input, usage-limit/edge-of-boundary cases, and the full integration flow through to persistence — not just the model in isolation.

---

## 15. Local Development Workflow

```bash
# First-time setup
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

pip install -r requirements.txt
cp .env.example .env            # then fill in real local values
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver      # http://127.0.0.1:8000/
```

```bash
# Day-to-day commands
python manage.py makemigrations         # after any model change
python manage.py migrate
python manage.py test                   # full suite
python manage.py test <AppName>         # one app
python manage.py shell                  # interactive ORM shell
python manage.py collectstatic          # before any production-like run
```

- Local dev should use `EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"` so OTP/notification emails print to the terminal instead of requiring real SMTP credentials.
- Keep a `populate_db` (or `loaddata` fixtures) management command for seeding realistic sample data — mark it clearly destructive in its help text and docstring if it wipes existing rows.
- Add a `cleanup_expired_tokens` (or similarly named) management command for any expiring-token model (OTP, password reset) and actually schedule it (cron/systemd timer/Celery beat) in production — an unscheduled cleanup command is just dead code.

---

## 16. Deployment & Production

### 16.1 Generic Production Checklist (any host)

- [ ] `DEBUG = False`
- [ ] Strong, unique `SECRET_KEY` generated for this environment (never reused from dev)
- [ ] `ALLOWED_HOSTS` set to the real domain(s) only
- [ ] `CSRF_TRUSTED_ORIGINS` set to `https://` real domains only
- [ ] Real email backend configured (SMTP), console backend removed
- [ ] `python manage.py collectstatic --noinput` run
- [ ] `python manage.py migrate` run
- [ ] Database backup strategy in place (automated dumps for Postgres; file-level backup + WAL consideration for SQLite, though prefer Postgres at this stage)
- [ ] All webhook secrets rotated from any value that was ever exposed in dev/testing
- [ ] Security headers verified (HSTS, X-Frame-Options, CSP) with a live header check, not just settings inspection
- [ ] Error monitoring wired up (see §17)
- [ ] Static/media file serving confirmed (via Nginx/whitenoise/CDN — not Django's dev server in production)

### 16.2 Platform Notes

- **VPS (Gunicorn + Nginx)**: Nginx serves `static/`/`media/` directly and reverse-proxies everything else to Gunicorn; use `whitenoise` if you'd rather not configure Nginx for static files.
- **PaaS (Railway/Render/Heroku-style)**: usually wants a `Procfile`/`gunicorn` entrypoint and `DATABASE_URL` env var — pair with `dj-database-url` to parse it.
- **PythonAnywhere (free tier)**: no `collectstatic` needed if serving directly from `STATICFILES_DIRS`; remember the outbound-request restriction from §11.1 if integrating external webhooks.
- Whatever the host, **never run `runserver` in production** — it's single-threaded, unoptimized, and not security-hardened for public traffic.

---

## 17. Logging & Monitoring

```python
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {"class": "logging.StreamHandler"},
    },
    "root": {"handlers": ["console"], "level": "INFO"},
    "loggers": {
        "django.request": {"handlers": ["console"], "level": "ERROR", "propagate": False},
    },
}
```
- Never log full request bodies, passwords, OTP codes, or full email addresses at `INFO`/`DEBUG` level in a way that could leak into shared logs — mask or omit (`u***@example.com`) if logging email-related activity at all.
- Wire up an error tracker (Sentry or equivalent) in production so unhandled exceptions are visible immediately rather than discovered via a user complaint.

---

## 18. Common Task Recipes

### Adding a New Feature/Model to an Existing App
1. Add/update the model in `<App>/models.py` (verbose_name, indexes, `on_delete` chosen deliberately).
2. `python manage.py makemigrations <App> && python manage.py migrate`.
3. Register in `<App>/admin.py` (list_display, list_filter, prepopulated_fields if there's a slug).
4. Add the view in `<App>/views.py`, using `select_related`/`prefetch_related` from the start.
5. Add the URL in `<App>/urls.py` under its `app_name` namespace.
6. Create the template in `<App>/templates/<App>/`, extending `shared/base.html`, overriding `title`/`description`/`canonical`.
7. Add to the sitemap if it's a public page with a detail URL.
8. Write at least one test covering the new model/view's core behavior.

### Adding a New Public API Endpoint (for n8n/automation/mobile)
1. Add the view with explicit authentication — Basic Auth + `is_staff` check, or a shared-secret header, never unauthenticated `@csrf_exempt`.
2. `@require_http_methods(["POST"])` (or appropriate methods) + `@csrf_exempt` only here, on this server-to-server endpoint.
3. Add the URL under a dedicated `/api/` prefix.
4. If routed through a Cloudflare Worker/proxy, add the path to its allowlist.
5. Rate-limit it if it's expensive or could be hit repeatedly.

### Adding a New Custom Admin Panel Section
1. Add the view in the custom admin app, decorated with `@staff_required`.
2. Add the form (ModelForm) if it involves create/edit.
3. Add the URL under the admin panel's namespace.
4. Create the template extending `shared/admin_base.html`.
5. Add the sidebar link in the admin base template.

### Adding/Modifying Site-Wide Settings
1. Add the field to the `SiteSetting` model.
2. Migrate.
3. Add the field to the admin form for site settings.
4. Invalidate the settings cache key on save.
5. Access in templates via `{{ site.field_name }}` — never re-query the singleton manually in a view.

---

## 19. Troubleshooting Guide

| Symptom | Likely Cause | Fix |
|---|---|---|
| Slugs are empty or numeric-only for non-English titles | Missing `allow_unicode=True` on `SlugField`/`slugify()` | Add it to the field and the save-time slug generation |
| OTP/notification emails never arrive in production but work in dev | Still using console email backend, or webhook secret mismatch between Django/Worker/automation tool | Verify `EMAIL_BACKEND`, and that the shared secret is identical across every hop |
| 403 on a custom admin panel page | `request.user.is_staff` is `False` for that account | Set `is_staff=True` on the user, or check the `staff_required` decorator is correctly applied |
| Rate limiting "doesn't work" in production but worked locally | Using `LocMemCache` with multiple gunicorn workers — each worker has its own counter | Switch the cache backend to Redis/Memcached for any production deployment with >1 worker process |
| Random `MultipleObjectsReturned` on a "singleton" settings model | Race condition in `get_or_create(pk=1)` under concurrent first-request load, or someone created a second row manually | Wrap `load()`/`get_or_create` in a migration-time data fixture that creates pk=1 once, and disable "add" in the admin |
| Images not compressing on upload | Pillow not installed, or the compression call isn't wired into `save()`/a signal | Confirm `Pillow` in `requirements.txt` and that every relevant `ImageField`'s save path actually calls the compression helper |
| Migrations conflict after a merge | Two branches added migrations with the same dependency graph position | `python manage.py makemigrations --merge` |
| Site looks broken/unstyled after deploy | `collectstatic` not run, or static files misconfigured for the host | Run `collectstatic --noinput`; confirm `STATIC_ROOT`/`STATIC_URL` match the web server config |
| Checkout occasionally oversells stock under concurrent orders | No locking on the stock decrement | Wrap the decrement in `transaction.atomic()` with `select_for_update()` |

---

## 20. Master Pre-Launch Checklist

**Security**
- [ ] No secrets in source control (including `.env.example`)
- [ ] `DEBUG=False`, strong `SECRET_KEY`, real `ALLOWED_HOSTS`
- [ ] All forms have CSRF tokens; zero unjustified `@csrf_exempt`
- [ ] Rate limits on login, OTP, password reset, checkout, contact form
- [ ] File uploads validated (extension + size) and images compressed
- [ ] Security headers verified live (HSTS, X-Frame-Options, CSP without `unsafe-inline`)
- [ ] Ownership checks on every user-specific view, not just `@login_required`

**Database**
- [ ] Production database choice matches concurrency needs (Postgres if concurrent writes)
- [ ] Indexes on hot filter/order fields
- [ ] `on_delete` chosen deliberately on every FK
- [ ] Backups scheduled and tested (a backup nobody has restored from is not a backup)

**SEO**
- [ ] Unique title + meta description per page
- [ ] Sitemap includes every public model and static page
- [ ] `robots.txt` correctly disallows admin/account/api paths
- [ ] OG tags + canonical URL on every shareable page
- [ ] Unicode slugs verified on real non-English content

**Performance**
- [ ] N+1 queries checked with `select_related`/`prefetch_related` on list/detail views
- [ ] Cache backend appropriate for the number of worker processes
- [ ] Static assets minified, lazy-loaded images below the fold

**Operations**
- [ ] Logging configured, no sensitive data logged
- [ ] Error tracking wired up
- [ ] Expiring-token cleanup command scheduled
- [ ] Local dev setup documented and verified by following it from a clean clone
