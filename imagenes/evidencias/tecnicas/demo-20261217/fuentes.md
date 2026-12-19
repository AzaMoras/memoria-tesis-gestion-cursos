# Fragmentos de implementación

Fuente: revisión 929e117 del 17 de diciembre de 2026. Se indican los archivos y se muestran extractos cortos del código de la revisión.

## Ruta pública protegida para solicitar la inscripción

[Archivo en la revisión](https://github.com/AzaMoras/tesis-sistema-gestor-cursos/blob/929e117/routes/web.php#L31).

```php
Route::middleware(['auth:web', 'cuenta.activa', 'verified'])->group(function (): void {
    Route::post('/cursos/{curso}/grupos/{grupo}/inscripcion', [InscripcionGratuitaController::class, 'store'])
        ->whereNumber(['curso', 'grupo'])->middleware('throttle:inscripcion-gratuita')->name('inscripciones.gratuitas.store');
    Route::get('/mis-cursos', MisCursosController::class)->name('mis-cursos');
    Route::get('/mis-cursos/{inscripcion}/aula', AulaVirtualController::class)
        ->whereNumber('inscripcion')->name('aula.show');
    Route::controller(CancelacionInscripcionController::class)->prefix('mis-cursos/{inscripcion}/cancelar')
        ->whereNumber('inscripcion')->group(function (): void {
            Route::get('/', 'confirmar')->name('inscripciones.cancelar');
            Route::post('/', 'guardar')->name('inscripciones.cancelar.store');
        });
```

## Controlador de registro

[Archivo en la revisión](https://github.com/AzaMoras/tesis-sistema-gestor-cursos/blob/929e117/app/Http/Controllers/RegistroController.php#L21).

```php

    public function store(RegistroRequest $request, RegistroParticipanteService $registro, RetornoInscripcion $retorno): RedirectResponse
    {
        $datos = $request->validated();
        $user = $registro->registrar($datos['name'], $datos['email'], $datos['password']);
        Auth::guard('web')->login($user);
        $request->session()->regenerate();
        $request->session()->forget('url.intended');

        // El evento se emite después de persistir ambos registros.
        $verificacionHabilitada = config('auth.verification.enabled');
```

## Relación entre grupos e instructores

[Archivo en la revisión](https://github.com/AzaMoras/tesis-sistema-gestor-cursos/blob/929e117/app/Models/Grupo.php#L54).

```php

    public function instructores(): BelongsToMany
    {
        return $this->belongsToMany(Instructor::class, 'grupo_instructor', 'grupo_id', 'instructor_id')
            ->using(GrupoInstructor::class)
            ->withPivot('funcion', 'fecha_asignacion');
    }

}
```

## Transacción para conservar historial y liberar cupo

[Archivo en la revisión](https://github.com/AzaMoras/tesis-sistema-gestor-cursos/blob/929e117/app/Services/InscripcionService.php#L241).

```php

    public function cancelar(User $actor, int $institucionId, int $inscripcionId, string $motivo): Inscripcion
    {
        return DB::transaction(function () use ($actor, $institucionId, $inscripcionId, $motivo): Inscripcion {
            $inscripcion = $this->inscripcionParaCancelar($actor, $institucionId, $inscripcionId, true);
            $anterior = $inscripcion->estado;
            $cancelada = $this->reglas->estado('inscripcion.cancelada');
            $datos = Validator::make(['motivo' => trim($motivo)], [
                'motivo' => ['required', 'string', 'max:'.self::MAX_MOTIVO_CANCELACION],
            ], ['motivo.max' => 'El motivo no puede superar los '.self::MAX_MOTIVO_CANCELACION.' caracteres.'])->validate();

```

## Middleware de contexto institucional

[Archivo en la revisión](https://github.com/AzaMoras/tesis-sistema-gestor-cursos/blob/929e117/app/Http/Middleware/GestionUsuariosMiddleware.php#L14).

```php

    public function handle(Request $request, Closure $next): Response
    {
        [$actor, $institucion] = $this->contexto($request);
        $this->usuarios->autorizar($actor, $institucion->id);
        $respuesta = $next($request);
        $respuesta->headers->set('Cache-Control', 'private, no-store');

        return $respuesta;
    }
}
```

## Servicio de aceptación de invitación

[Archivo en la revisión](https://github.com/AzaMoras/tesis-sistema-gestor-cursos/blob/929e117/app/Services/InvitacionesCuenta.php#L135).

```php

    public function aceptar(
        #[\SensitiveParameter] string $token,
        #[\SensitiveParameter] string $password,
        #[\SensitiveParameter] string $confirmacion,
    ): bool {
        if (! $this->disponible() || ! preg_match('/\A[a-f0-9]{64}\z/', $token)) {
            return false;
        }
        Validator::make(['password' => $password, 'password_confirmation' => $confirmacion], [
            'password' => ['bail', 'required', function (string $campo, string $valor, Closure $fallar): void {
```
