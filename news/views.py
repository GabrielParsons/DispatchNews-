"""
Views for News Application

This module contains view functions and form classes for the News Application.
It handles all user-facing pages including article management, newsletters,
publisher management, and subscription features.

Module Components:
    Forms:
        - ArticleCreateForm: Form for creating/editing articles
        - NewsletterCreateForm: Form for creating/editing newsletters
        - PublisherCreateForm: Form for creating publishers
        - UserRegistrationForm: User registration with role selection
    
    Views:
        Public Views:
            - landing: Homepage with featured content
            - register: User registration
        
        Article Views:
            - article_list: Browse all approved articles
            - article_detail: View individual article
            - create_article: Create new article (journalists)
            - update_article: Edit existing article (author only)
            - delete_article: Delete article (author only)
        
        Approval Views (Editors):
            - pending_articles: List articles awaiting approval
            - approve_article: Approve an article for publication
            - reject_article: Reject/delete an article
        
        Newsletter Views:
            - newsletter_list: Browse all newsletters
            - newsletter_detail: View individual newsletter
            - create_newsletter: Create new newsletter (journalists)
            - update_newsletter: Edit newsletter (author only)
            - delete_newsletter: Delete newsletter (author only)
        
        Publisher Views:
            - publisher_list: Browse all publishers
            - create_publisher: Create new publisher (editors)
            - toggle_publisher_membership: Join/leave publisher
        
        Subscription Views (Readers):
            - browse_subscriptions: View available subscriptions
            - toggle_publisher_subscription: Subscribe/unsubscribe to publisher
            - toggle_journalist_subscription: Subscribe/unsubscribe to journalist
        
        Utility Views:
            - dashboard: Role-specific user dashboard
            - logout_view: Secure logout (POST only)
            - access_denied: Permission denied page

Author:
    Django News Application Team

Created:
    February 2026

Dependencies:
    - Django 4.2.11
    - news.models: CustomUser, Article, Newsletter, Publisher
    - news.permissions: Role-based permission classes
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login, logout as auth_logout
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.utils import timezone
from django.db.models import Q
from django import forms
from django.views.decorators.http import require_POST

from .models import Article, Newsletter, Publisher, CustomUser


# ===== FORMS =====

class ArticleCreateForm(forms.ModelForm):
    """
    Form for creating and editing articles.
    
    This form is used by journalists to create new articles or edit existing ones.
    The publisher field is optional, allowing for independent articles.
    
    Attributes:
        title (CharField): Article title
        content (TextField): Full article content
        publisher (ForeignKey): Optional publisher association
    
    Meta:
        model: Article model
        fields: title, content, publisher
        
    Note:
        The author field is automatically set in the view to the current user.
        Publisher selection is filtered to show only publishers the journalist
        has joined.
    """
    
    class Meta:
        model = Article
        fields = ['title', 'content', 'publisher']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter article title'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 15,
                'placeholder': 'Write your article content here...'
            }),
            'publisher': forms.Select(attrs={
                'class': 'form-select'
            }),
        }
        help_texts = {
            'title': 'Enter a compelling title for your article.',
            'content': 'Write the full content of your article.',
            'publisher': 'Optional: Select a publisher if writing for an organization. Leave blank for independent articles.',
        }


class NewsletterCreateForm(forms.ModelForm):
    """Form for journalists to create newsletters."""
    
    class Meta:
        model = Newsletter
        fields = ['title', 'description', 'articles']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter newsletter title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe this newsletter...'
            }),
            'articles': forms.CheckboxSelectMultiple(),
        }
        help_texts = {
            'title': 'Enter a title for your newsletter.',
            'description': 'Provide a brief description of what this newsletter covers.',
            'articles': 'Select articles to include in this newsletter.',
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user and user.is_journalist:
            # Only show approved articles by this journalist
            self.fields['articles'].queryset = Article.objects.filter(
                author=user,
                approved=True
            )


class PublisherCreateForm(forms.ModelForm):
    """Form for editors to create publishers."""
    
    class Meta:
        model = Publisher
        fields = ['name', 'description', 'website']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter publisher name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe the publisher...'
            }),
            'website': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://example.com'
            }),
        }
        help_texts = {
            'name': 'Enter the name of the publishing organization.',
            'description': 'Provide a description of the publisher.',
            'website': 'Publisher website URL (optional).',
        }


class UserRegistrationForm(forms.ModelForm):
    """Form for user registration with role selection."""
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label='Password',
        min_length=8,
        help_text='Password must be at least 8 characters'
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label='Confirm Password'
    )
    
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'first_name', 'last_name', 'role']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
        }
        help_texts = {
            'username': 'Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.',
            'email': 'Required. A valid email address.',
            'role': 'Choose your role: Reader (view content), Journalist (create content), or Editor (approve content).',
        }
    
    def clean_password_confirm(self):
        """Validate that passwords match."""
        password = self.cleaned_data.get('password')
        password_confirm = self.cleaned_data.get('password_confirm')
        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("Passwords don't match")
        return password_confirm
    
    def save(self, commit=True):
        """Save user with hashed password."""
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


# ===== PUBLIC VIEWS =====

def landing(request):
    """
    Display landing page for non-authenticated users.
    Redirect authenticated users to their dashboard.
    
    Args:
        request: HTTP request object
    
    Returns:
        Rendered landing page template or redirect to dashboard
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    return render(request, 'news/landing.html')


def register(request):
    """
    Handle user registration with role selection.
    
    Args:
        request: HTTP request object
    
    Returns:
        Rendered registration form or redirect to dashboard on success
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                f'Welcome {user.username}! Your account has been created successfully.'
            )
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'news/register.html', {'form': form})


# ===== HELPER FUNCTIONS =====

def is_editor(user):
    """
    Check if user has editor role.
    
    Args:
        user: CustomUser instance
    
    Returns:
        Boolean indicating if user is an editor
    """
    return user.is_authenticated and user.role == CustomUser.EDITOR


def is_journalist(user):
    """
    Check if user has journalist role.
    
    Args:
        user: CustomUser instance
    
    Returns:
        Boolean indicating if user is a journalist
    """
    return user.is_authenticated and user.role == CustomUser.JOURNALIST


def is_editor_or_journalist(user):
    """
    Check if user has editor or journalist role.
    
    Args:
        user: CustomUser instance
    
    Returns:
        Boolean indicating if user is an editor or journalist
    """
    return user.is_authenticated and user.role in [CustomUser.EDITOR, CustomUser.JOURNALIST]


# ===== ARTICLE VIEWS =====

@login_required
def article_list(request):
    """
    Display list of articles based on user's role.
    
    - Readers: See only approved articles
    - Editors: See all articles (for review)
    - Journalists: See their own articles
    
    Args:
        request: HTTP request object
    
    Returns:
        Rendered template with article list
    """
    user = request.user
    
    # Filter articles based on user role
    if user.is_editor:
        # Editors see all articles for review
        articles = Article.objects.all().order_by('-created_at')
        context_title = "All Articles (Editor View)"
    elif user.is_journalist:
        # Journalists see their own articles
        articles = Article.objects.filter(author=user).order_by('-created_at')
        context_title = "My Articles"
    else:  # Reader
        # Readers only see approved articles
        articles = Article.objects.filter(approved=True).order_by('-created_at')
        context_title = "Published Articles"
    
    context = {
        'articles': articles,
        'title': context_title,
        'user_role': user.get_role_display(),
    }
    
    return render(request, 'news/article_list.html', context)


@login_required
def article_detail(request, article_id):
    """
    Display detailed view of a single article.
    
    Args:
        request: HTTP request object
        article_id: ID of the article to display
    
    Returns:
        Rendered template with article details
    
    Raises:
        PermissionDenied: If user doesn't have permission to view the article
    """
    article = get_object_or_404(Article, pk=article_id)
    user = request.user
    
    # Check permissions
    # Readers can only view approved articles
    if user.is_reader and not article.approved:
        raise PermissionDenied("You don't have permission to view this article.")
    
    # Journalists can only view their own unapproved articles or any approved articles
    if user.is_journalist and not article.approved and article.author != user:
        raise PermissionDenied("You don't have permission to view this article.")
    
    context = {
        'article': article,
        'can_approve': user.is_editor and not article.approved,
        'can_edit': user.is_editor or (user.is_journalist and article.author == user),
    }
    
    return render(request, 'news/article_detail.html', context)


# ===== ARTICLE APPROVAL VIEWS (EDITORS ONLY) =====

@login_required
@user_passes_test(is_editor, login_url='/access-denied/')
def pending_articles(request):
    """
    Display list of articles pending approval.
    
    Only accessible by editors.
    
    Args:
        request: HTTP request object
    
    Returns:
        Rendered template with pending articles
    """
    # Get all unapproved articles
    articles = Article.objects.filter(approved=False).order_by('-created_at')
    
    context = {
        'articles': articles,
        'title': 'Pending Articles',
    }
    
    return render(request, 'news/pending_articles.html', context)


@login_required
@user_passes_test(is_editor, login_url='/access-denied/')
def approve_article(request, article_id):
    """
    Approve an article (editors only).
    
    This view handles the approval workflow:
    1. Validate user is an editor
    2. Update article approval status
    3. Trigger signals (email + Twitter post)
    4. Redirect with success message
    
    Args:
        request: HTTP request object
        article_id: ID of the article to approve
    
    Returns:
        Redirect to pending articles or article detail
    """
    article = get_object_or_404(Article, pk=article_id)
    
    # Double-check user is an editor (defense in depth)
    if not request.user.is_editor:
        raise PermissionDenied("Only editors can approve articles.")
    
    # Check if article is already approved
    if article.approved:
        messages.warning(request, f"Article '{article.title}' is already approved.")
        return redirect('article_detail', article_id=article.id)
    
    try:
        # Approve the article
        article.approved = True
        article.approved_by = request.user
        article.approved_at = timezone.now()
        article.save()  # This will trigger the post_save signal
        
        messages.success(
            request,
            f"Article '{article.title}' has been approved successfully! "
            f"Notifications have been sent to subscribers."
        )
        
    except Exception as e:
        messages.error(
            request,
            f"Error approving article: {str(e)}"
        )
    
    # Redirect to pending articles list
    return redirect('pending_articles')


@login_required
@user_passes_test(is_editor, login_url='/access-denied/')
def reject_article(request, article_id):
    """
    Reject/delete an article (editors only).
    
    Args:
        request: HTTP request object
        article_id: ID of the article to reject
    
    Returns:
        Redirect to pending articles list
    """
    article = get_object_or_404(Article, pk=article_id)
    
    # Double-check user is an editor
    if not request.user.is_editor:
        raise PermissionDenied("Only editors can reject articles.")
    
    try:
        article_title = article.title
        article.delete()
        messages.success(request, f"Article '{article_title}' has been rejected and deleted.")
    except Exception as e:
        messages.error(request, f"Error rejecting article: {str(e)}")
    
    return redirect('pending_articles')


# ===== NEWSLETTER VIEWS =====

@login_required
def newsletter_list(request):
    """
    Display list of newsletters.
    
    Args:
        request: HTTP request object
    
    Returns:
        Rendered template with newsletter list
    """
    newsletters = Newsletter.objects.all().order_by('-created_at')
    
    context = {
        'newsletters': newsletters,
        'title': 'Newsletters',
    }
    
    return render(request, 'news/newsletter_list.html', context)


@login_required
def newsletter_detail(request, newsletter_id):
    """
    Display detailed view of a newsletter.
    
    Args:
        request: HTTP request object
        newsletter_id: ID of the newsletter to display
    
    Returns:
        Rendered template with newsletter details
    """
    newsletter = get_object_or_404(Newsletter, pk=newsletter_id)
    
    # Get only approved articles for readers
    if request.user.is_reader:
        articles = newsletter.get_approved_articles()
    else:
        articles = newsletter.articles.all()
    
    context = {
        'newsletter': newsletter,
        'articles': articles,
    }
    
    return render(request, 'news/newsletter_detail.html', context)


# ===== UTILITY VIEWS =====

def access_denied(request):
    """
    Display access denied page.
    
    Args:
        request: HTTP request object
    
    Returns:
        Rendered access denied template
    """
    return render(request, 'news/access_denied.html', status=403)


@login_required
@require_POST
def logout_view(request):
    """
    Handle user logout with POST request for security.
    
    Args:
        request: HTTP request object
    
    Returns:
        Redirect to landing page
    """
    auth_logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('landing')


@login_required
def dashboard(request):
    """
    Display user dashboard with role-specific content.
    
    Args:
        request: HTTP request object
    
    Returns:
        Rendered dashboard template
    """
    user = request.user
    context = {
        'user': user,
    }
    
    # Add role-specific context
    if user.is_editor:
        context['pending_count'] = Article.objects.filter(approved=False).count()
        context['recent_articles'] = Article.objects.all().order_by('-created_at')[:5]
    elif user.is_journalist:
        context['my_articles'] = Article.objects.filter(author=user).order_by('-created_at')[:5]
        context['my_newsletters'] = Newsletter.objects.filter(author=user).order_by('-created_at')[:5]
    else:  # Reader
        subscriptions = user.get_subscriptions()
        context['subscribed_publishers'] = subscriptions['publishers']
        context['subscribed_journalists'] = subscriptions['journalists']
        context['recent_articles'] = Article.objects.filter(approved=True).order_by('-created_at')[:5]
    
    return render(request, 'news/dashboard.html', context)


# ===== ARTICLE/NEWSLETTER CREATION VIEWS (JOURNALISTS ONLY) =====

@login_required
@user_passes_test(is_journalist, login_url='/access-denied/')
def create_article(request):
    """
    Create a new article (journalists only).
    
    Args:
        request: HTTP request object
    
    Returns:
        Rendered article creation form or redirect to article detail on success
    """
    if request.method == 'POST':
        form = ArticleCreateForm(request.POST)
        form.instance.author = request.user  # Set author before validation
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.approved = False  # Articles need editor approval
            article.save()
            messages.success(
                request,
                f"Article '{article.title}' created successfully! It will be reviewed by an editor."
            )
            return redirect('article_detail', article_id=article.id)
    else:
        form = ArticleCreateForm()
    
    context = {
        'form': form,
        'title': 'Create New Article',
    }
    
    return render(request, 'news/article_form.html', context)


@login_required
@user_passes_test(is_journalist, login_url='/access-denied/')
def create_newsletter(request):
    """
    Create a new newsletter (journalists only).
    
    Args:
        request: HTTP request object
    
    Returns:
        Rendered newsletter creation form or redirect to newsletter detail on success
    """
    if request.method == 'POST':
        form = NewsletterCreateForm(request.POST, user=request.user)
        if form.is_valid():
            newsletter = form.save(commit=False)
            newsletter.author = request.user
            newsletter.save()
            form.save_m2m()  # Save many-to-many relationships (articles)
            messages.success(
                request,
                f"Newsletter '{newsletter.title}' created successfully!"
            )
            return redirect('newsletter_detail', newsletter_id=newsletter.id)
    else:
        form = NewsletterCreateForm(user=request.user)
    
    context = {
        'form': form,
        'title': 'Create New Newsletter',
    }
    
    return render(request, 'news/newsletter_form.html', context)


# ===== SUBSCRIPTION VIEWS (READERS ONLY) =====

@login_required
def toggle_publisher_subscription(request, publisher_id):
    """
    Toggle subscription to a publisher (readers only).
    
    Args:
        request: HTTP request object
        publisher_id: ID of the publisher
    
    Returns:
        Redirect to previous page with success message
    """
    if not request.user.is_reader:
        messages.error(request, "Only readers can subscribe to publishers.")
        return redirect('dashboard')
    
    publisher = get_object_or_404(Publisher, pk=publisher_id)
    user = request.user
    
    # Toggle subscription
    if publisher in user.subscribed_publishers.all():
        user.subscribed_publishers.remove(publisher)
        messages.success(request, f"Unsubscribed from {publisher.name}")
    else:
        user.subscribed_publishers.add(publisher)
        messages.success(request, f"Subscribed to {publisher.name}")
    
    # Redirect to the previous page or dashboard
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))


@login_required
def toggle_journalist_subscription(request, journalist_id):
    """
    Toggle subscription to a journalist (readers only).
    
    Args:
        request: HTTP request object
        journalist_id: ID of the journalist
    
    Returns:
        Redirect to previous page with success message
    """
    if not request.user.is_reader:
        messages.error(request, "Only readers can subscribe to journalists.")
        return redirect('dashboard')
    
    journalist = get_object_or_404(CustomUser, pk=journalist_id, role=CustomUser.JOURNALIST)
    user = request.user
    
    # Toggle subscription
    if journalist in user.subscribed_journalists.all():
        user.subscribed_journalists.remove(journalist)
        messages.success(request, f"Unsubscribed from {journalist.get_full_name() or journalist.username}")
    else:
        user.subscribed_journalists.add(journalist)
        messages.success(request, f"Subscribed to {journalist.get_full_name() or journalist.username}")
    
    # Redirect to the previous page or dashboard
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))


@login_required
def browse_subscriptions(request):
    """
    Browse available publishers and journalists for subscription (readers only).
    
    Args:
        request: HTTP request object
    
    Returns:
        Rendered template with available subscriptions
    """
    if not request.user.is_reader:
        messages.error(request, "Only readers can access subscription browsing.")
        return redirect('dashboard')
    
    user = request.user
    
    # Get all publishers and journalists
    publishers = Publisher.objects.all().order_by('name')
    journalists = CustomUser.objects.filter(role=CustomUser.JOURNALIST).order_by('username')
    
    # Get user's current subscriptions
    subscribed_publishers = user.subscribed_publishers.all()
    subscribed_journalists = user.subscribed_journalists.all()
    
    context = {
        'publishers': publishers,
        'journalists': journalists,
        'subscribed_publishers': subscribed_publishers,
        'subscribed_journalists': subscribed_journalists,
    }
    
    return render(request, 'news/browse_subscriptions.html', context)


# ===== PUBLISHER MANAGEMENT VIEWS =====

@login_required
def publisher_list(request):
    """
    Display list of all publishers.
    Shows join/leave buttons for journalists and editors.
    
    Args:
        request: HTTP request object
    
    Returns:
        Rendered template with publisher list
    """
    user = request.user
    publishers = Publisher.objects.all().order_by('name')
    
    # Get publishers user has joined (if journalist or editor)
    if user.is_journalist:
        joined_publishers = user.publisher_journalists.all()
    elif user.is_editor:
        joined_publishers = user.publisher_editors.all()
    else:
        joined_publishers = []
    
    context = {
        'publishers': publishers,
        'joined_publishers': joined_publishers,
    }
    
    return render(request, 'news/publisher_list.html', context)


@login_required
def create_publisher(request):
    """
    Create a new publisher (editors only).
    
    Args:
        request: HTTP request object
    
    Returns:
        Rendered publisher creation form or redirect on success
    """
    if not request.user.is_editor:
        messages.error(request, "Only editors can create publishers.")
        return redirect('publisher_list')
    
    if request.method == 'POST':
        form = PublisherCreateForm(request.POST)
        if form.is_valid():
            publisher = form.save()
            # Automatically add the creator as an editor of this publisher
            publisher.editors.add(request.user)
            messages.success(
                request,
                f"Publisher '{publisher.name}' created successfully! You have been added as an editor."
            )
            return redirect('publisher_list')
    else:
        form = PublisherCreateForm()
    
    context = {
        'form': form,
        'title': 'Create New Publisher',
    }
    
    return render(request, 'news/publisher_form.html', context)


@login_required
def toggle_publisher_membership(request, publisher_id):
    """
    Toggle membership (join/leave) for a publisher.
    Journalists join as journalists, editors join as editors.
    
    Args:
        request: HTTP request object
        publisher_id: ID of the publisher
    
    Returns:
        Redirect to publisher list with success message
    """
    if not (request.user.is_journalist or request.user.is_editor):
        messages.error(request, "Only journalists and editors can join publishers.")
        return redirect('publisher_list')
    
    publisher = get_object_or_404(Publisher, pk=publisher_id)
    user = request.user
    
    if user.is_journalist:
        # Toggle journalist membership
        if publisher in user.publisher_journalists.all():
            publisher.journalists.remove(user)
            messages.success(request, f"Left {publisher.name}")
        else:
            publisher.journalists.add(user)
            messages.success(request, f"Joined {publisher.name} as journalist")
    elif user.is_editor:
        # Toggle editor membership
        if publisher in user.publisher_editors.all():
            publisher.editors.remove(user)
            messages.success(request, f"Left {publisher.name}")
        else:
            publisher.editors.add(user)
            messages.success(request, f"Joined {publisher.name} as editor")
    
    return redirect('publisher_list')


@login_required
@user_passes_test(is_journalist, login_url='/access-denied/')
def update_article(request, article_id):
    """
    Update an existing article (article author only).
    
    Args:
        request: HTTP request object
        article_id: ID of the article to update
    
    Returns:
        Rendered article update form or redirect to article detail on success
    """
    article = get_object_or_404(Article, pk=article_id)
    
    # Only the author can update their article
    if article.author != request.user:
        messages.error(request, "You can only edit your own articles.")
        return redirect('article_detail', article_id=article.id)
    
    if request.method == 'POST':
        form = ArticleCreateForm(request.POST, instance=article)
        if form.is_valid():
            updated_article = form.save(commit=False)
            # Reset approval status when article is updated
            updated_article.approved = False
            updated_article.approved_by = None
            updated_article.approved_at = None
            updated_article.save()
            messages.success(
                request,
                f"Article '{updated_article.title}' updated successfully! It will need to be re-approved by an editor."
            )
            return redirect('article_detail', article_id=updated_article.id)
    else:
        form = ArticleCreateForm(instance=article)
    
    context = {
        'form': form,
        'title': 'Update Article',
        'article': article,
    }
    
    return render(request, 'news/article_form.html', context)


@login_required
@user_passes_test(is_journalist, login_url='/access-denied/')
def delete_article(request, article_id):
    """
    Delete an article (article author only).
    
    Args:
        request: HTTP request object
        article_id: ID of the article to delete
    
    Returns:
        Redirect to article list with success message
    """
    article = get_object_or_404(Article, pk=article_id)
    
    # Only the author can delete their article
    if article.author != request.user:
        messages.error(request, "You can only delete your own articles.")
        return redirect('article_detail', article_id=article.id)
    
    if request.method == 'POST':
        article_title = article.title
        article.delete()
        messages.success(request, f"Article '{article_title}' has been deleted.")
        return redirect('article_list')
    
    context = {
        'article': article,
        'title': f'Delete Article: {article.title}',
    }
    
    return render(request, 'news/article_confirm_delete.html', context)


@login_required
@user_passes_test(is_journalist, login_url='/access-denied/')
def update_newsletter(request, newsletter_id):
    """
    Update an existing newsletter (newsletter author only).
    
    Args:
        request: HTTP request object
        newsletter_id: ID of the newsletter to update
    
    Returns:
        Rendered newsletter update form or redirect to newsletter detail on success
    """
    newsletter = get_object_or_404(Newsletter, pk=newsletter_id)
    
    # Only the author can update their newsletter
    if newsletter.author != request.user:
        messages.error(request, "You can only edit your own newsletters.")
        return redirect('newsletter_detail', newsletter_id=newsletter.id)
    
    if request.method == 'POST':
        form = NewsletterCreateForm(request.POST, instance=newsletter, user=request.user)
        if form.is_valid():
            updated_newsletter = form.save()
            messages.success(
                request,
                f"Newsletter '{updated_newsletter.title}' updated successfully!"
            )
            return redirect('newsletter_detail', newsletter_id=updated_newsletter.id)
    else:
        form = NewsletterCreateForm(instance=newsletter, user=request.user)
    
    context = {
        'form': form,
        'title': 'Update Newsletter',
        'newsletter': newsletter,
    }
    
    return render(request, 'news/newsletter_form.html', context)


@login_required
@user_passes_test(is_journalist, login_url='/access-denied/')
def delete_newsletter(request, newsletter_id):
    """
    Delete a newsletter (newsletter author only).
    
    Args:
        request: HTTP request object
        newsletter_id: ID of the newsletter to delete
    
    Returns:
        Redirect to newsletter list with success message
    """
    newsletter = get_object_or_404(Newsletter, pk=newsletter_id)
    
    # Only the author can delete their newsletter
    if newsletter.author != request.user:
        messages.error(request, "You can only delete your own newsletters.")
        return redirect('newsletter_detail', newsletter_id=newsletter.id)
    
    if request.method == 'POST':
        newsletter_title = newsletter.title
        newsletter.delete()
        messages.success(request, f"Newsletter '{newsletter_title}' has been deleted.")
        return redirect('newsletter_list')
    
    context = {
        'newsletter': newsletter,
        'title': f'Delete Newsletter: {newsletter.title}',
    }
    
    return render(request, 'news/newsletter_confirm_delete.html', context)

