<?php

namespace App\Http\Controllers;

use App\Http\Requests\StorePertenenciaPrincipalRequest;
use App\Http\Requests\UpdatePertenenciaPrincipalRequest;
use App\Http\Resources\PertenenciaPrincipalResource;
use App\Models\PertenenciaPrincipal;
use Inertia\Inertia;

class PertenenciaPrincipalController extends Controller
{
    public function index()
    {
        return Inertia::render('Pertenencias/Index', [
            'pertenencias' => PertenenciaPrincipalResource::collection(
                PertenenciaPrincipal::with('especificas')->orderBy('nombre')->get()
            ),
        ]);
    }

    public function show(PertenenciaPrincipal $pertenenciaPrincipal)
    {
        return new PertenenciaPrincipalResource($pertenenciaPrincipal->load('especificas'));
    }

    public function store(StorePertenenciaPrincipalRequest $request)
    {
        PertenenciaPrincipal::create($request->validated());

        return redirect()->back()->with('success', 'Pertenencia principal creada.');
    }

    public function update(UpdatePertenenciaPrincipalRequest $request, PertenenciaPrincipal $pertenenciaPrincipal)
    {
        $pertenenciaPrincipal->update($request->validated());

        return redirect()->back()->with('success', 'Pertenencia principal actualizada.');
    }

    public function destroy(PertenenciaPrincipal $pertenenciaPrincipal)
    {
        $pertenenciaPrincipal->delete();

        return redirect()->back()->with('success', 'Pertenencia principal eliminada.');
    }
}
