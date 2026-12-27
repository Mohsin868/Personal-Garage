from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login

from .forms import RegistrationForm


def register(request):

    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            login(request, user)

            messages.success(
                request,
                'Your account has been created successfully!'
            )

            return redirect('home')

        else:
            messages.error(
                request,
                'Please correct the errors below.'
            )

    else:
        form = RegistrationForm()

    return render(
        request,
        'registration/register.html',
        {'form': form}
    )