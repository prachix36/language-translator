from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from deep_translator import GoogleTranslator
from PIL import Image
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from .models import Translation
from django.utils import timezone
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


# ==============================
# 🟩 Register View
# ==============================
def user_register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        # Check passwords
        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return redirect('register')

        # Check if username or email already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('register')
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect('register')

        # Create user
        user = User.objects.create_user(username=username, email=email, password=password1)
        user.save()
        messages.success(request, "Account created successfully! You can now log in.")
        return redirect('login')

    return render(request, 'core/register.html')

# ==============================
# 🟦 Login View
# ==============================
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        # If user entered email, convert it to username
        if email and not username:
            try:
                user_obj = User.objects.get(email=email)
                username = user_obj.username
            except User.DoesNotExist:
                messages.error(request, "No account found with this email.")
                return redirect('login')

        # Authenticate user
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('home')
        else:
            messages.error(request, "Invalid username/email or password.")
            return redirect('login')

    return render(request, 'core/login.html')


# ==============================
# 🟨 Logout View
# ==============================
@login_required(login_url='login')
def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('login')


# ==============================
# 🟧 Protected Home View
# ==============================
@login_required(login_url='login')
def home(request):
    return render(request, 'core/home.html')



@login_required(login_url='login')
def translation_history(request):
    return render(request, 'core/history.html')

@login_required(login_url='login')
def profile_page(request):
    return render(request, 'core/profile.html')


@login_required(login_url='login')
def translate_page(request):
    translated_text = None
    ocr_text = None

    if request.method == 'POST':
        source_lang = request.POST.get('source_lang', 'auto')
        target_lang = request.POST.get('target_lang', 'en')
        input_file = request.FILES.get('image')
        source_text = request.POST.get('text_to_translate')

        # CASE 1: TEXT TRANSLATION
        if source_text:
            try:
                translated_text = GoogleTranslator(source=source_lang, target=target_lang).translate(source_text)
            except Exception as e:
                print("Translation error:", e)
                translated_text = "(Translation failed)"
            
            # Always save
            Translation.objects.create(
                user=request.user,
                original_text=source_text,
                translated_text=translated_text,
                source_language=source_lang,
                target_language=target_lang,
                input_file=None
            )
            

        # CASE 2: IMAGE OCR + TRANSLATION
        elif input_file:
            try:
                img = Image.open(input_file)
                ocr_text = pytesseract.image_to_string(img)
                print("OCR text:", repr(ocr_text))  # Debug print

                if not ocr_text.strip():
                    ocr_text = "(No readable text found)"
                    translated_text = ""
                else:
                    translated_text = GoogleTranslator(source=source_lang, target=target_lang).translate(ocr_text)

                # Always save — even if empty
                Translation.objects.create(
                    user=request.user,
                    original_text=ocr_text,
                    translated_text=translated_text or "",
                    source_language=source_lang,
                    target_language=target_lang,
                    input_file=input_file
                )
                

            except Exception as e:
                print("OCR/Translation error:", e)
                ocr_text = "(Error reading image)"
                translated_text = ""

    # ✅ Always render, outside the if-block (you did this right)
    return render(request, 'core/translate.html', {
        'translated_text': translated_text,
        'ocr_text': ocr_text
    })

@login_required(login_url='login')
def translation_history(request):
    histories = Translation.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'core/history.html', {'histories': histories})

@login_required(login_url='login')
def profile_page(request):
    return render(request, 'core/profile.html')

@login_required(login_url='login')
def delete_account(request):
    if request.method == 'POST':
        user = request.user

        # delete related translations (cascade should handle, but safe to ensure)
        user.translations.all().delete()

        username = user.username
        user.delete()

        logout(request)
        messages.success(request, f"Your account '{username}' has been deleted successfully.")
        return redirect('login')

    return render(request, 'core/delete_account_confirm.html')