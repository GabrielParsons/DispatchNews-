.. _signals-label:

Signals
=======

.. automodule:: news.signals
   :members:
   :undoc-members:
   :show-inheritance:

Overview
--------

Django signals enable decoupled communication between components. The News App uses signals
for post-approval notifications and social media integration.

Signal Handlers
---------------

send_approval_email
~~~~~~~~~~~~~~~~~~~

.. autofunction:: news.signals.send_approval_email

Sends email notification to article authors when their articles are approved.

**Trigger:** ``post_save`` signal on ``Article`` model when ``is_approved`` changes to ``True``

**Parameters:**

* ``sender``: Article model class
* ``instance``: The article instance being saved
* ``created``: Boolean indicating if this is a new instance
* ``**kwargs``: Additional signal arguments

**Email Details:**

* **Subject:** "Your article '{title}' has been approved!"
* **From:** ``DEFAULT_FROM_EMAIL`` setting
* **To:** Article author's email
* **Content:** Approval notification with article title

**Example Email:**

.. code-block:: text

   Subject: Your article 'Breaking News Story' has been approved!
   
   Dear Author,
   
   Your article 'Breaking News Story' has been reviewed and approved for publication.
   It is now live on the News App platform.
   
   Thank you for your contribution!
   
   Best regards,
   The News App Team

**Configuration:**

Requires email settings in ``settings.py``:

.. code-block:: python

   EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
   EMAIL_HOST = 'smtp.gmail.com'
   EMAIL_PORT = 587
   EMAIL_USE_TLS = True
   EMAIL_HOST_USER = 'your-email@example.com'
   EMAIL_HOST_PASSWORD = 'your-app-password'
   DEFAULT_FROM_EMAIL = 'news@example.com'

post_to_twitter
~~~~~~~~~~~~~~~

.. autofunction:: news.signals.post_to_twitter

Automatically posts article links to Twitter when articles are approved.

**Trigger:** ``post_save`` signal on ``Article`` model when ``is_approved`` changes to ``True``

**Parameters:**

* ``sender``: Article model class
* ``instance``: The article instance being saved
* ``created``: Boolean indicating if this is a new instance
* ``**kwargs``: Additional signal arguments

**Tweet Format:**

.. code-block:: text

   New article published: {article_title} {article_url}

**Example Tweet:**

.. code-block:: text

   New article published: Breaking News Story http://example.com/articles/123/

**Implementation Note:**

Currently uses placeholder logic. To enable, integrate Twitter API:

.. code-block:: python

   import tweepy
   
   def post_to_twitter(sender, instance, created, **kwargs):
       if instance.is_approved and not created:
           # Get previously saved state to detect approval change
           try:
               old_instance = Article.objects.get(pk=instance.pk)
               if old_instance.is_approved != instance.is_approved:
                   # Twitter API integration
                   auth = tweepy.OAuthHandler(CONSUMER_KEY, CONSUMER_SECRET)
                   auth.set_access_token(ACCESS_TOKEN, ACCESS_TOKEN_SECRET)
                   api = tweepy.API(auth)
                   
                   tweet = f"New article published: {instance.title} {instance.get_absolute_url()}"
                   api.update_status(tweet)
           except Article.DoesNotExist:
               pass

Signal Registration
-------------------

Signals are registered in ``news/apps.py``:

.. code-block:: python

   class NewsConfig(AppConfig):
       default_auto_field = 'django.db.models.BigAutoField'
       name = 'news'
       
       def ready(self):
           import news.signals  # Import signals to register them

Signal Flow
-----------

Article Approval Workflow:

1. Editor approves article via web interface or API
2. ``Article.save()`` is called with ``is_approved=True``
3. ``post_save`` signal fires
4. ``send_approval_email()`` handler executes:
   
   * Checks if approval status changed
   * Sends email to author
   * Logs email send attempt

5. ``post_to_twitter()`` handler executes:
   
   * Checks if approval status changed
   * Posts to Twitter (if configured)
   * Logs Twitter post attempt

.. graphviz::

   digraph signal_flow {
      rankdir=LR;
      node [shape=box];
      
      approve [label="Editor\nApproves"];
      save [label="Article.save()"];
      signal [label="post_save\nSignal"];
      email [label="Send Email"];
      twitter [label="Post Twitter"];
      
      approve -> save;
      save -> signal;
      signal -> email;
      signal -> twitter;
   }

Error Handling
--------------

Both signal handlers include error handling to prevent failures from disrupting the save operation:

.. code-block:: python

   def send_approval_email(sender, instance, created, **kwargs):
       try:
           # Email sending logic
           send_mail(...)
       except Exception as e:
           # Log error but don't raise
           print(f"Failed to send approval email: {e}")

This ensures that:

* Article save completes even if email fails
* Application remains stable
* Errors are logged for debugging

Testing Signals
---------------

Test signal handlers independently:

.. code-block:: python

   from django.test import TestCase
   from django.core import mail
   from news.models import Article, CustomUser
   
   class SignalTests(TestCase):
       def test_approval_email_sent(self):
           # Create author and article
           author = CustomUser.objects.create_user(
               username='author',
               email='author@example.com',
               role='Author'
           )
           article = Article.objects.create(
               title='Test Article',
               content='Test content',
               author=author,
               is_approved=False
           )
           
           # Clear mail outbox
           mail.outbox = []
           
           # Approve article
           article.is_approved = True
           article.save()
           
           # Check email sent
           self.assertEqual(len(mail.outbox), 1)
           self.assertIn('approved', mail.outbox[0].subject.lower())
           self.assertEqual(mail.outbox[0].to, [author.email])

Disabling Signals
-----------------

For testing or maintenance, disable signals temporarily:

.. code-block:: python

   from django.db.models.signals import post_save
   from news.models import Article
   from news.signals import send_approval_email
   
   # Disconnect signal
   post_save.disconnect(send_approval_email, sender=Article)
   
   # Perform operations without signal
   article.is_approved = True
   article.save()  # No email sent
   
   # Reconnect signal
   post_save.connect(send_approval_email, sender=Article)

Best Practices
--------------

1. **Keep handlers lightweight** - Avoid long-running tasks in signal handlers
2. **Handle errors gracefully** - Don't let signal failures break saves
3. **Use async for heavy tasks** - Consider Celery for email/API calls
4. **Test signal behavior** - Verify signals fire in expected scenarios
5. **Document side effects** - Make signal behavior visible to developers

Future Enhancements
-------------------

Potential signal additions:

* **New reader notification** - Welcome email on user registration
* **Weekly digest** - Scheduled signal for newsletter compilation
* **Article analytics** - Track views via post-access signal
* **Moderation alerts** - Notify editors of new submissions
