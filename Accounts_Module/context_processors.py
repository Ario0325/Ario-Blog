def user_context(request):
    return {
        'is_authenticated': request.user.is_authenticated,
        'current_user': request.user if request.user.is_authenticated else None,
    }


def admin_notifications(request):
    if not request.user.is_authenticated or not request.user.is_staff:
        return {}
    from Blog_Module.models import Comment
    from Core_Module.models import ContactMessage
    pending_comments = Comment.objects.filter(is_approved=False).count()
    unread_messages = ContactMessage.objects.filter(is_read=False).count()
    return {
        'pending_comments_count': pending_comments,
        'unread_messages_count': unread_messages,
    }
