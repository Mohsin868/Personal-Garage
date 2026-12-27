
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta

from .models import Car, MaintenanceRecord
from .forms import CarForm
from .maintenance_forms import MaintenanceRecordForm
from django.db.models import Q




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

    # Maintenance reminders for the logged-in user's vehicles.
    today = timezone.localdate()
    upcoming_limit = today + timedelta(days=30)

    maintenance_records = MaintenanceRecord.objects.filter(
        car__owner=request.user
    ).filter(
        Q(next_service_date__isnull=False) |
        Q(next_service_mileage__isnull=False)
    ).select_related('car').order_by('next_service_date', 'id')

    overdue_services = []
    upcoming_services = []
    scheduled_services = []
    mileage_update_services = []

    for record in maintenance_records:

        current_mileage = record.car.current_odometer
        target_mileage = record.next_service_mileage
        target_date = record.next_service_date

        date_overdue = (
            target_date is not None and target_date < today
        )

        mileage_overdue = (
            target_mileage is not None
            and current_mileage > 0
            and current_mileage >= target_mileage
        )

        date_upcoming = (
            target_date is not None
            and today <= target_date <= upcoming_limit
        )

        mileage_remaining = None

        if target_mileage is not None and current_mileage > 0:
            mileage_remaining = target_mileage - current_mileage

        mileage_upcoming = (
            mileage_remaining is not None
            and 0 < mileage_remaining <= 500
        )

        if date_overdue or mileage_overdue:
            overdue_services.append(record)

        elif date_upcoming or mileage_upcoming:
            upcoming_services.append(record)

        elif (
            target_date is not None
            or mileage_remaining is not None
            and mileage_remaining > 500
        ):
            scheduled_services.append(record)

        if target_mileage is not None and current_mileage == 0:
            mileage_update_services.append(record)

    overdue_count = len(overdue_services)
    upcoming_count = len(upcoming_services)

    context = {
        'cars': cars,
        'total_cars': user_cars.count(),
        'latest_model_year': latest_car.model_year if latest_car else '—',
        'engine_types': user_cars.values('engine').distinct().count(),
        'search_query': search_query,
        'year_filter': year_filter,
        'engine_filter': engine_filter,

        'overdue_services': overdue_services,
        'upcoming_services': upcoming_services,
        'scheduled_services': scheduled_services,
        'overdue_count': overdue_count,
        'upcoming_count': upcoming_count,
        'mileage_update_services': mileage_update_services,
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
    car = get_object_or_404(Car, id=car_id, owner=request.user)

    maintenance_records = car.maintenance_records.all()

    total_maintenance_cost = sum(
        (record.cost for record in maintenance_records),
        start=0
    )

    context = {
        'car': car,
        'maintenance_records': maintenance_records,
        'total_maintenance_cost': total_maintenance_cost,
    }

    return render(request, 'car_detail.html', context)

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


@login_required
def add_maintenance(request, car_id):
    car = get_object_or_404(Car, id=car_id, owner=request.user)

    if request.method == 'POST':
        form = MaintenanceRecordForm(request.POST)

        if form.is_valid():
            record = form.save(commit=False)
            record.car = car
            record.save()

            messages.success(
                request,
                'Maintenance record added successfully!'
            )
            return redirect('car_detail', car_id=car.id)
    else:
        form = MaintenanceRecordForm()

    return render(
        request,
        'maintenance_form.html',
        {'form': form, 'car': car, 'page_title': 'Add Maintenance Record'}
    )


@login_required
def edit_maintenance(request, record_id):
    record = get_object_or_404(
        MaintenanceRecord,
        id=record_id,
        car__owner=request.user
    )

    if request.method == 'POST':
        form = MaintenanceRecordForm(request.POST, instance=record)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Maintenance record updated successfully!'
            )
            return redirect('car_detail', car_id=record.car.id)
    else:
        form = MaintenanceRecordForm(instance=record)

    return render(
        request,
        'maintenance_form.html',
        {
            'form': form,
            'car': record.car,
            'page_title': 'Edit Maintenance Record'
        }
    )


@login_required
def delete_maintenance(request, record_id):
    record = get_object_or_404(
        MaintenanceRecord,
        id=record_id,
        car__owner=request.user
    )

    car_id = record.car.id

    if request.method == 'POST':
        record.delete()
        messages.success(
            request,
            'Maintenance record deleted successfully!'
        )
        return redirect('car_detail', car_id=car_id)

    return render(
        request,
        'delete_maintenance.html',
        {'record': record}
    )
