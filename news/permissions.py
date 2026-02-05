"""
Custom Permission Classes for News API

This module defines Django REST Framework permission classes that implement
role-based access control for the News Application API. Permissions are
based on the CustomUser role field (READER, JOURNALIST, EDITOR).

Permission Classes:
    Role-Based Permissions:
        IsEditor: Allows access only to users with Editor role
        IsJournalist: Allows access only to users with Journalist role
        IsReader: Allows access only to users with Reader role
        IsEditorOrJournalist: Allows access to Editors or Journalists
    
    Object-Level Permissions:
        CanModifyArticle: Author or Editor can modify article
        CanApproveArticle: Only Editors can approve articles
        CanViewArticle: Role-based viewing (readers see approved only)
    
    Combined Permissions:
        IsJournalistOrReadOnly: Journalists can write, others can read
        IsEditorOrReadOnly: Editors can write, others can read

Usage Example:
    # In ViewSet or APIView
    class ArticleViewSet(viewsets.ModelViewSet):
        permission_classes = [IsAuthenticated, CanModifyArticle]
    
    # Multiple permissions (all must pass)
    permission_classes = [IsAuthenticated, IsJournalist, CanModifyArticle]

Permission Logic:
    - All permissions require authentication
    - Role checks are performed against request.user.role
    - Object permissions check ownership or role-based rules
    - SAFE_METHODS (GET, HEAD, OPTIONS) typically allowed for read-only

Author:
    Django News Application Team

Created:
    February 2026

Dependencies:
    - Django REST Framework permissions.BasePermission
    - news.models.CustomUser for role constants
"""

from rest_framework import permissions
from .models import CustomUser


class IsEditor(permissions.BasePermission):
    """
    Permission class to check if user has Editor role.
    """
    
    def has_permission(self, request, view):
        """Check if user is an editor."""
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == CustomUser.EDITOR
        )


class IsJournalist(permissions.BasePermission):
    """
    Permission class to check if user has Journalist role.
    """
    
    def has_permission(self, request, view):
        """Check if user is a journalist."""
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == CustomUser.JOURNALIST
        )


class IsReader(permissions.BasePermission):
    """
    Permission class to check if user has Reader role.
    """
    
    def has_permission(self, request, view):
        """Check if user is a reader."""
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == CustomUser.READER
        )


class IsEditorOrJournalist(permissions.BasePermission):
    """
    Permission class to check if user has Editor or Journalist role.
    """
    
    def has_permission(self, request, view):
        """Check if user is an editor or journalist."""
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role in [CustomUser.EDITOR, CustomUser.JOURNALIST]
        )


class IsJournalistOrReadOnly(permissions.BasePermission):
    """
    Permission class that allows:
    - Journalists to create articles
    - Anyone authenticated to read
    """
    
    def has_permission(self, request, view):
        """Check permissions based on request method."""
        # Read permissions are allowed to any authenticated user
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        
        # Write permissions only for journalists
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == CustomUser.JOURNALIST
        )


class CanModifyArticle(permissions.BasePermission):
    """
    Permission class for article modification.
    
    - Editors can modify any article
    - Journalists can only modify their own articles
    - Readers cannot modify articles
    """
    
    def has_object_permission(self, request, view, obj):
        """Check if user can modify the article."""
        # Read permissions for authenticated users
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        
        # Editors can modify any article
        if request.user.role == CustomUser.EDITOR:
            return True
        
        # Journalists can only modify their own articles
        if request.user.role == CustomUser.JOURNALIST:
            return obj.author == request.user
        
        # Readers cannot modify
        return False


class CanApproveArticle(permissions.BasePermission):
    """
    Permission class for article approval.
    
    Only editors can approve articles.
    """
    
    def has_permission(self, request, view):
        """Check if user can approve articles."""
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == CustomUser.EDITOR
        )
    
    def has_object_permission(self, request, view, obj):
        """Check if user can approve this specific article."""
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == CustomUser.EDITOR
        )


class CanViewArticle(permissions.BasePermission):
    """
    Permission class for viewing articles.
    
    - Readers can only view approved articles
    - Editors can view all articles
    - Journalists can view their own articles (approved or not) and all approved articles
    """
    
    def has_object_permission(self, request, view, obj):
        """Check if user can view this article."""
        user = request.user
        
        # Not authenticated - no access
        if not user or not user.is_authenticated:
            return False
        
        # Editors can view all articles
        if user.role == CustomUser.EDITOR:
            return True
        
        # Approved articles visible to all authenticated users
        if obj.approved:
            return True
        
        # Journalists can view their own unapproved articles
        if user.role == CustomUser.JOURNALIST and obj.author == user:
            return True
        
        # Readers cannot view unapproved articles
        return False
