import os
from django.conf import settings
from .forms import PaymentScreenshotForm
def payment(request):
	uploaded_url = None
	from .models import PaymentScreenshot, EventSelection
	import sys
	if request.method == 'POST':
		print('DEBUG: Payment form submitted', file=sys.stderr)
		form = PaymentScreenshotForm(request.POST, request.FILES)
		if form.is_valid():
			print('DEBUG: Payment form is valid', file=sys.stderr)
			event_selection = EventSelection.objects.last()
			screenshot_file = form.cleaned_data['screenshot']
			payment_screenshot = PaymentScreenshot.objects.create(
				event_selection=event_selection,
				screenshot=screenshot_file
			)
			print(f'DEBUG: PaymentScreenshot saved with id {payment_screenshot.id}', file=sys.stderr)
			uploaded_url = payment_screenshot.screenshot.url
		else:
			print('DEBUG: Payment form is invalid', file=sys.stderr)
	return render(request, 'payment.html', {'uploaded_url': uploaded_url})
from django import forms


class LandingForm(forms.Form):
	name = forms.CharField(max_length=100, required=True)
	phone = forms.CharField(max_length=15, required=True, label='Phone Number')
	dob = forms.DateField(required=True, label='Date of Birth', widget=forms.DateInput(attrs={'type': 'date'}))

def landing_form(request):
	from .models import FormDetails
	import sys
	if request.method == 'POST':
		print('DEBUG: Landing form submitted', file=sys.stderr)
		form = LandingForm(request.POST)
		if form.is_valid():
			print('DEBUG: Landing form is valid', file=sys.stderr)
			form_details = FormDetails.objects.create(
				name=form.cleaned_data['name'],
				phone=form.cleaned_data['phone'],
				dob=form.cleaned_data['dob']
			)
			print(f'DEBUG: FormDetails saved with id {form_details.id}', file=sys.stderr)
			return redirect('event_list')
		else:
			print('DEBUG: Landing form is invalid', file=sys.stderr)
	else:
		form = LandingForm()
	return render(request, 'landing_form.html', {'form': form})
from django.shortcuts import render, get_object_or_404
from .models import Event, Seat

def event_list(request):
	events = Event.objects.all()
	if not events:
		# Add sample events if none exist
		Event.objects.create(
			name='Rock Concert',
			description='Enjoy a night of rock music with top bands.',
			date='2025-12-10 19:00',
			location='City Arena'
		)
		Event.objects.create(
			name='Stand-up Comedy',
			description='Laugh out loud with the best comedians.',
			date='2025-12-15 20:00',
			location='Comedy Club'
		)
		Event.objects.create(
			name='Movie Premiere',
			description='Be the first to watch the latest blockbuster.',
			date='2025-12-20 18:30',
			location='Grand Cinema'
		)
		events = Event.objects.all()
	return render(request, 'event_list.html', {'events': events})

def event_detail(request, event_id):
	event = get_object_or_404(Event, pk=event_id)
	seats = event.seats.all()
	return render(request, 'event_detail.html', {'event': event, 'seats': seats})

from django.http import JsonResponse
def seat_selection(request, event_id):
	event = get_object_or_404(Event, pk=event_id)
	seats = event.seats.all()
	from .models import FormDetails, EventSelection, SeatSelection
	import sys
	user = FormDetails.objects.last()
	if request.method == 'POST':
		print('DEBUG: Seat selection form submitted', file=sys.stderr)
		# Handle AJAX request
		if request.headers.get('x-requested-with') == 'XMLHttpRequest':
			import json
			data = json.loads(request.body)
			selected_seats = data.get('selected_seats', [])
			booked = []
			failed = []
			if user:
				event_selection = EventSelection.objects.create(user=user, event=event)
				print(f'DEBUG: EventSelection saved with id {event_selection.id}', file=sys.stderr)
				for seat_id in selected_seats:
					try:
						seat = Seat.objects.get(seat_number=seat_id, event=event)
						if not seat.is_booked:
							seat.is_booked = True
							seat.save()
							seat_selection = SeatSelection.objects.create(event_selection=event_selection, seat=seat)
							print(f'DEBUG: SeatSelection saved with id {seat_selection.id}', file=sys.stderr)
							booked.append(seat_id)
						else:
							failed.append(seat_id)
					except Seat.DoesNotExist:
						failed.append(seat_id)
			else:
				print('DEBUG: No user found for seat selection', file=sys.stderr)
				failed.extend(selected_seats)
			return JsonResponse({'success': True, 'booked': booked, 'failed': failed})
		else:
			selected_seats = request.POST.getlist('selected_seats')
			success = False
			if user:
				event_selection = EventSelection.objects.create(user=user, event=event)
				print(f'DEBUG: EventSelection saved with id {event_selection.id}', file=sys.stderr)
				for seat_id in selected_seats:
					seat = Seat.objects.get(id=seat_id, event=event)
					if not seat.is_booked:
						seat.is_booked = True
						seat.save()
						seat_selection = SeatSelection.objects.create(event_selection=event_selection, seat=seat)
						print(f'DEBUG: SeatSelection saved with id {seat_selection.id}', file=sys.stderr)
						success = True
			else:
				print('DEBUG: No user found for seat selection', file=sys.stderr)
			return render(request, 'seat.html', {'event': event, 'seats': seats, 'success': success})
	return render(request, 'seat.html', {'event': event, 'seats': seats})


from django.shortcuts import redirect
from django import forms

class EventForm(forms.ModelForm):
	class Meta:
		model = Event
		fields = ['name', 'description', 'date', 'location']

def add_event(request):
	if request.method == 'POST':
		form = EventForm(request.POST)
		if form.is_valid():
			form.save()
			return redirect('event_list')
	else:
		form = EventForm()
	return render(request, 'add_event.html', {'form': form})
