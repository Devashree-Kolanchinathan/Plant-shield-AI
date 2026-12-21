from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView, PasswordResetView, PasswordChangeView
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.views import View
from django.contrib.auth.decorators import login_required 
from django.contrib.auth import logout as auth_logout
import numpy as np
import joblib
from .forms import RegisterForm, LoginForm, UpdateUserForm, UpdateProfileForm


from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.decorators import login_required
from django.forms import inlineformset_factory, models

from django.contrib import messages
from . models import UserImageModel
import joblib
import numpy as np
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from .models import UserImageModel
from .forms import UserImageForm
import numpy as np
import joblib
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.shortcuts import render
from .forms import UserImageForm1
from sklearn.metrics import precision_recall_curve
from django.shortcuts import render
from django.core.mail import EmailMessage

from django.shortcuts import render
from keras.models import load_model
from PIL import Image, ImageOps
import numpy as np
from tensorflow import keras
from django.shortcuts import redirect, render
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.decorators import login_required
from django.forms import inlineformset_factory, models
from django.contrib import messages
from django.views.decorators import gzip
from django.http import StreamingHttpResponse
import numpy as np
import joblib
from . import forms
from .models import UserImageModel
from .models import UserImageModel1
import cv2
import matplotlib.pyplot as plt
import matplotlib as mpl
mpl.rcParams['figure.figsize'] = (12, 12)
mpl.rcParams['axes.grid'] = False
import time
from  joblib import load
import pyttsx3
import threading
import time


def home(request):
    return render(request, 'users/home.html')

@login_required(login_url='users-register')


def index(request):
    return render(request, 'app/index.html')

class RegisterView(View):
    form_class = RegisterForm
    initial = {'key': 'value'}
    template_name = 'users/register.html'

    def dispatch(self, request, *args, **kwargs):
        # will redirect to the home page if a user tries to access the register page while logged in
        if request.user.is_authenticated:
            return redirect(to='/')

        # else process dispatch as it otherwise normally would
        return super(RegisterView, self).dispatch(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        form = self.form_class(initial=self.initial)
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST)

        if form.is_valid():
            form.save()

            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}')

            return redirect(to='login')

        return render(request, self.template_name, {'form': form})


# Class based view that extends from the built in login view to add a remember me functionality

class CustomLoginView(LoginView):
    form_class = LoginForm

    def form_valid(self, form):
        remember_me = form.cleaned_data.get('remember_me')

        if not remember_me:
            # set session expiry to 0 seconds. So it will automatically close the session after the browser is closed.
            self.request.session.set_expiry(0)

            # Set session as modified to force data updates/cookie to be saved.
            self.request.session.modified = True

        # else browser session will be as long as the session cookie time "SESSION_COOKIE_AGE" defined in settings.py
        return super(CustomLoginView, self).form_valid(form)


class ResetPasswordView(SuccessMessageMixin, PasswordResetView):
    template_name = 'users/password_reset.html'
    email_template_name = 'users/password_reset_email.html'
    subject_template_name = 'users/password_reset_subject'
    success_message = "We've emailed you instructions for setting your password, " \
                      "if an account exists with the email you entered. You should receive them shortly." \
                      " If you don't receive an email, " \
                      "please make sure you've entered the address you registered with, and check your spam folder."
    success_url = reverse_lazy('users-home')


class ChangePasswordView(SuccessMessageMixin, PasswordChangeView):
    template_name = 'users/change_password.html'
    success_message = "Successfully Changed Your Password"
    success_url = reverse_lazy('users-home')


@login_required
def profile(request):
    if request.method == 'POST':
        user_form = UpdateUserForm(request.POST, instance=request.user)
        profile_form = UpdateProfileForm(request.POST, request.FILES, instance=request.user.profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile is updated successfully')
            return redirect(to='users-profile')
    else:
        # Ensure that the user has a profile
        profile, created = Profile.objects.get_or_create(user=request.user)
        user_form = UpdateUserForm(instance=request.user)
        profile_form = UpdateProfileForm(instance=profile)

    return render(request, 'users/profile.html', {'user_form': user_form, 'profile_form': profile_form})




import numpy as np
from PIL import Image, ImageOps
from django.shortcuts import render
from keras.models import load_model
from . import forms
from .models import UserImageModel, UserImageModel1

import os
import numpy as np
from PIL import Image, ImageOps
from django.conf import settings
from django.shortcuts import render
from tensorflow.keras.models import load_model
from . import forms
from .models import UserImageModel  # Make sure to import your model

# Load crop model once globally
CROP_MODEL_PATH = os.path.join(settings.BASE_DIR, "users", "crop.h5")
if not os.path.exists(CROP_MODEL_PATH):
    raise FileNotFoundError(f"Crop model file not found at {CROP_MODEL_PATH}")
CROP_MODEL = load_model(CROP_MODEL_PATH)

# Define crop disease classes
CROP_CLASSES = [
    "Anthracnose", "Apple_Scab", "Botrytis", "Brown_Rot",
    "Cedar_Apple_Rust", "Crown_Gall", "Downy_Mildew",
    "Fire_Blight", "Leaf_Spots", "Mosaic_Virus",
    "Powdery_Mildew", "Verticillium"
]

def model(request):
    print("HI")

    if request.method == "POST":
        form = forms.UserImageForm(request.POST, request.FILES)
        if form.is_valid():
            print("HIFORM")
            obj = form.save()  # Save and get instance directly
        else:
            return render(request, "app/deploy_8.html", {
                "form": form,
                "error": "Invalid form submission."
            })

        latest_image = obj

        # Preprocess uploaded image
        try:
            image_path = latest_image.image.path  # Get actual file path
            image = Image.open(image_path).convert("RGB")
            image = ImageOps.fit(image, (224, 224), method=Image.Resampling.LANCZOS)
            image_array = np.asarray(image)
            normalized_image_array = (image_array.astype(np.float32) / 127.0) - 1
            data = np.ndarray(shape=(1, 224, 224, 3), dtype=np.float32)
            data[0] = normalized_image_array
        except Exception as e:
            return render(request, "app/deploy_8.html", {
                "form": form,
                "error": f"Error processing image: {str(e)}"
            })

        # Make prediction
        try:
            prediction = CROP_MODEL.predict(data)
            predicted_class = CROP_CLASSES[np.argmax(prediction)]
            print(f"Predicted Crop Disease: {predicted_class}")
        except Exception as e:
            return render(request, "app/deploy_8.html", {
                "form": form,
                "error": f"Error making prediction: {str(e)}"
            })

        # Save prediction to DB
        latest_image.label = predicted_class
        latest_image.save()

        return render(request, "app/output.html", {
            "form": form,
            "obj": latest_image,
            "predict": predicted_class
        })

    # GET request
    form = forms.UserImageForm()
    return render(request, "app/deploy_8.html", {"form": form})



def model_db(request):
    data = UserImageModel.objects.all()
    return render(request, "app/model_db.html", {"models": data})
import os
import numpy as np
from PIL import Image, ImageOps
from django.conf import settings
from django.shortcuts import render
from tensorflow.keras.models import load_model
from . import forms

# Optional: Load the model once globally to improve performance
MODEL_PATH = os.path.join(settings.BASE_DIR, "users", "pest.h5")
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model file not found at {MODEL_PATH}")
PEST_MODEL = load_model(MODEL_PATH)

# Class names for prediction
PEST_CLASSES = [
    "ants", "bees", "beetle", "catterpillar", "earthworms",
    "earwig", "grasshopper", "moth", "slug", "snail", "wasp", "weevil"
]

def model1(request):
    print("HI")

    if request.method == "POST":
        form = forms.UserImageForm1(request.POST, request.FILES)
        if form.is_valid():
            print("HIFORM")
            obj = form.save()  # Save and get instance
        else:
            return render(request, "pest/deploy_9.html", {
                "form": form,
                "error": "Invalid form submission."
            })

        latest_image = obj

        # Preprocess uploaded image
        try:
            image_path = latest_image.image.path
            image = Image.open(image_path).convert("RGB")
            image = ImageOps.fit(image, (224, 224), method=Image.Resampling.LANCZOS)
            image_array = np.asarray(image)
            normalized_image_array = (image_array.astype(np.float32) / 127.0) - 1
            data = np.ndarray(shape=(1, 224, 224, 3), dtype=np.float32)
            data[0] = normalized_image_array
        except Exception as e:
            return render(request, "pest/deploy_9.html", {
                "form": form,
                "error": f"Error processing image: {str(e)}"
            })

        # Make prediction
        try:
            prediction = PEST_MODEL.predict(data)
            predicted_class = PEST_CLASSES[np.argmax(prediction)]
            print(f"Predicted Pest: {predicted_class}")
        except Exception as e:
            return render(request, "pest/deploy_9.html", {
                "form": form,
                "error": f"Error making prediction: {str(e)}"
            })

        # Save predicted label to DB
        latest_image.label = predicted_class
        latest_image.save()

        return render(request, "pest/pest_output.html", {
            "form": form,
            "obj": latest_image,
            "predict": predicted_class
        })


    form = forms.UserImageForm1()
    return render(request, "pest/deploy_9.html", {"form": form})

def pest_db(request):
    data = UserImageModel1.objects.all()
    return render(request, "pest/pest_db.html", {"models": data})





def logout_view(request):  
    auth_logout(request)
    return redirect('/')



from django.shortcuts import render
from .models import Profile

def profile_list(request):
    profiles = Profile.objects.all()
    

    return render(request, 'app/profile_list.html', {'profiles': profiles})

            
      


