---
trigger: always_on
---

# Django & DRF Version Constraints

## Target Framework Versions
* **Django**: `4.2.16` (LTS)
* **Django REST Framework (DRF)**: `3.15.2` (or latest compatible `3.15.x`)
* **Python**: `3.10` / `3.11` / `3.12`

## Guidelines for Code Generation
1. **Django 4.2 Compatibility**:
   - Use `django.urls.path` and `re_path` instead of legacy `url()`.
   - Prefer `async` view functions and `os.path` / `pathlib.Path` standards compatible with Django 4.2+.
   - Use modern field options and class-based views (CBVs) or `@api_view` decorators conforming to Django 4.2 API standards.
   - Do NOT use features introduced in Django 5.0+ (such as `GeneratedField` or database-computed defaults).

2. **Django REST Framework 3.15 Compatibility**:
   - Write serializers using `serializers.ModelSerializer` or `serializers.Serializer`.
   - **Ninja-Ready DRF Endpoints**:
      - **View Structure**: Prefer `@api_view` function views or explicit `APIView` methods over `ModelViewSet` magic. This aligns directly with Django Ninja's route functions (`@api.get`, `@api.post`).
      - **Strict Type Annotations**: Require full Python type hints on all view arguments (e.g., `def list_items(request: Request, item_id: int) -> Response:`) and function return types.
      - **Decoupled Business Logic**: Move query filters, mutations, and domain logic into standalone service/selector functions rather than putting logic inside DRF Serializer `create()`/`update()` methods or ViewSet hooks.
      - **Symmetric Schemas**: Separate input payload serializers from output serializers (e.g., `ItemCreateSerializer` vs `ItemSchemaSerializer`) to mirror Django Ninja's Pydantic input schemas and `response=` models.
   - Standardize responses using `rest_framework.response.Response` and `rest_framework.status`.

## Authentication & User Model Guidelines

1. **Ninja-Ready Auth & Permissions**:
   - Use standard HTTP Bearer token headers (`Authorization: Bearer <token>`) rather than session cookies or custom headers.
   - Isolate permission logic into dedicated `BasePermission` classes or helper properties on the User model (e.g., `user.is_admin_user`) rather than inline `if` statements inside views.
   - Avoid overriding `request.user` or attaching custom attributes directly to `request`; rely on standard user model properties.

2. **Custom User Model**:
   - Always reference the custom user model using `settings.AUTH_USER_MODEL` for ForeignKeys/OneToOneFields.
   - Use `django.contrib.auth.get_user_model()` in application code and serializers.
