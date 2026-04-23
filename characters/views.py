from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages

from .models import Character
from .forms import CharacterForm, AttackFormSet


def character_list(request):
    characters = Character.objects.all().order_by('-updated_at')
    return render(request, 'characters/character_list.html', {'characters': characters})


def character_detail(request, pk):
    character = get_object_or_404(Character, pk=pk)
    return render(request, 'characters/character_detail.html', {'character': character})


def character_create(request):
    if request.method == 'POST':
        form = CharacterForm(request.POST)
        formset = AttackFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            character = form.save()
            formset.instance = character
            formset.save()
            messages.success(request, f'Character "{character.name}" created successfully!')
            return redirect('character_detail', pk=character.pk)
    else:
        form = CharacterForm()
        formset = AttackFormSet()
    return render(request, 'characters/character_form.html', {
        'form': form,
        'formset': formset,
        'action': 'Create',
    })


def character_edit(request, pk):
    character = get_object_or_404(Character, pk=pk)
    if request.method == 'POST':
        form = CharacterForm(request.POST, instance=character)
        formset = AttackFormSet(request.POST, instance=character)
        if form.is_valid() and formset.is_valid():
            character = form.save()
            formset.save()
            messages.success(request, f'Character "{character.name}" updated successfully!')
            return redirect('character_detail', pk=character.pk)
    else:
        form = CharacterForm(instance=character)
        formset = AttackFormSet(instance=character)
    return render(request, 'characters/character_form.html', {
        'form': form,
        'formset': formset,
        'character': character,
        'action': 'Edit',
    })


def character_delete(request, pk):
    character = get_object_or_404(Character, pk=pk)
    if request.method == 'POST':
        name = character.name
        character.delete()
        messages.success(request, f'Character "{name}" deleted.')
        return redirect('character_list')
    return render(request, 'characters/character_confirm_delete.html', {'character': character})
