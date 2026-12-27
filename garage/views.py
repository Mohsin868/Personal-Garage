
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Car
from .forms import CarForm


@login_required
def home(request):

    # Only show vehicles belonging to the logged-in user.
    cars = Car.objects.filter(
        owner=request.user
    ).order_by('-id')

    search_query = request.GET.get('search', '')
    year_filter = request.GET.get('year', '')
    engine_filter = request.GET.get('engine', '')

    if search_query:
        cars = cars.filter(name__icontains=search_query)

    if year_filter:
        cars = cars.filter(model_year=year_filter)

    if engine_filter:
        cars = cars.filter(engine__icontains=engine_filter)

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return render(request, 'partials/vehicle_list.html', {
            'cars': cars
        })

    # Statistics must also belong to the logged-in user.
    user_cars = Car.objects.filter(owner=request.user)

    latest_car = user_cars.order_by('-model_year').first()

    context = {
        'cars': cars,
        'total_cars': user_cars.count(),
        'latest_model_year': latest_car.model_year if latest_car else '—',
        'engine_types': user_cars.values('engine').distinct().count(),
        'search_query': search_query,
        'year_filter': year_filter,
        'engine_filter': engine_filter,
    }

    return render(request, 'home.html', context)


@login_required
def add_car(request):

    if request.method == 'POST':
        form = CarForm(
        request.POST,
        request.FILES,
        user=request.user
    )

        if form.is_valid():

            # Assign ownership automatically.
            car = form.save(commit=False)
            car.owner = request.user
            car.save()

            messages.success(
                request,
                f'{car.name} added successfully!'
            )

            return redirect('home')

        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        form = CarForm(user=request.user)

    return render(request, 'add_car.html', {'form': form})


@login_required
def car_detail(request, car_id):

    # Users cannot access another user's vehicle.
    car = get_object_or_404(
        Car,
        id=car_id,
        owner=request.user
    )

    return render(request, 'car_detail.html', {'car': car})



@login_required
def edit_car(request, car_id):

    car = get_object_or_404(
        Car,
        id=car_id,
        owner=request.user
    )

    if request.method == 'POST':
        form = CarForm(
            request.POST,
            request.FILES,
            instance=car,
            user=request.user
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                f'{car.name} updated successfully!'
            )

            return redirect('car_detail', car_id=car.id)

        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        form = CarForm(
            instance=car,
            user=request.user
        )

    return render(request, 'edit_car.html', {
        'form': form,
        'car': car
    })



@login_required
def delete_car(request, car_id):

    car = get_object_or_404(
        Car,
        id=car_id,
        owner=request.user
    )

    if request.method == 'POST':
        car_name = car.name
        car.delete()

        messages.warning(
            request,
            f'{car_name} deleted successfully!'
        )

        return redirect('home')

    return render(request, 'delete_car.html', {'car': car})
