import { Link } from '@inertiajs/react'
import AppLayout from '@/Layouts/AppLayout'

function Section({ title, children }) {
    return (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-6">
            <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-4">{title}</h2>
            {children}
        </div>
    )
}

function Field({ label, value }) {
    if (!value && value !== false) return null
    return (
        <div>
            <dt className="text-xs text-gray-500 mb-0.5">{label}</dt>
            <dd className="text-sm text-gray-900">{value}</dd>
        </div>
    )
}

export default function Show({ empresa }) {
    const e = empresa

    return (
        <AppLayout>
            {/* Header */}
            <div className="flex items-start justify-between mb-8">
                <div>
                    <div className="flex items-center gap-2 text-sm text-gray-400 mb-2">
                        <Link href="/empresas" className="hover:text-blue-600">Empresas</Link>
                        <span>/</span>
                        <span>{e.nombre}</span>
                    </div>
                    <h1 className="text-3xl font-bold text-gray-900">{e.nombre}</h1>
                    {e.pertenencia_principal && (
                        <span className="inline-block mt-2 px-3 py-1 bg-blue-50 text-blue-700 rounded-full text-sm font-medium">
                            {e.pertenencia_principal.nombre}
                        </span>
                    )}
                </div>
                <div className="flex gap-3">
                    <Link
                        href={`/empresas/${e.id}/edit`}
                        className="px-4 py-2 bg-white border border-gray-300 text-gray-700 text-sm font-medium rounded-lg hover:bg-gray-50 transition-colors"
                    >
                        Editar
                    </Link>
                    <Link
                        href={`/empresas/${e.id}`}
                        method="delete"
                        as="button"
                        onClick={ev => { if (!confirm(`¿Eliminar ${e.nombre}?`)) ev.preventDefault() }}
                        className="px-4 py-2 bg-red-600 text-white text-sm font-medium rounded-lg hover:bg-red-700 transition-colors"
                    >
                        Eliminar
                    </Link>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Columna izquierda */}
                <div className="lg:col-span-2 flex flex-col gap-6">
                    {/* Descripción */}
                    {e.descripcion?.descripcion && (
                        <Section title="Descripción">
                            <p className="text-gray-700 leading-relaxed">{e.descripcion.descripcion}</p>
                            {e.descripcion.pagina_web && (
                                <a
                                    href={e.descripcion.pagina_web}
                                    target="_blank"
                                    rel="noreferrer"
                                    className="inline-block mt-3 text-sm text-blue-600 hover:underline"
                                >
                                    {e.descripcion.pagina_web} ↗
                                </a>
                            )}
                        </Section>
                    )}

                    {/* Historia */}
                    {e.descripcion?.historia && (
                        <Section title="Historia">
                            <div
                                className="prose prose-sm max-w-none text-gray-700"
                                dangerouslySetInnerHTML={{ __html: e.descripcion.historia }}
                            />
                        </Section>
                    )}

                    {/* Ubicaciones */}
                    {e.ubicaciones?.length > 0 && (
                        <Section title="Ubicaciones">
                            <div className="flex flex-col gap-3">
                                {e.ubicaciones.map((u, i) => (
                                    <div key={i} className="flex items-start gap-3">
                                        <span className="text-gray-400 mt-0.5">📍</span>
                                        <div>
                                            <div className="text-sm text-gray-900">{u.ubicacion}</div>
                                            {u.coordenadas && (
                                                <div className="text-xs text-gray-400 mt-0.5">
                                                    {u.coordenadas.lat}, {u.coordenadas.lng}
                                                </div>
                                            )}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </Section>
                    )}
                </div>

                {/* Columna derecha */}
                <div className="flex flex-col gap-6">
                    {/* Rubros */}
                    {e.rubro && (
                        <Section title="Rubros">
                            <dl className="flex flex-col gap-3">
                                <Field label="Principal" value={e.rubro.rubro_principal?.nombre} />
                            </dl>
                            {e.rubro.id_rubros_adicionales?.length > 0 && (
                                <div className="mt-3">
                                    <p className="text-xs text-gray-500 mb-2">Secundarios</p>
                                    <div className="flex flex-wrap gap-1.5">
                                        {e.rubro.id_rubros_adicionales.map((id, i) => (
                                            <span key={i} className="px-2 py-0.5 bg-gray-100 text-gray-600 rounded-full text-xs">
                                                Rubro #{id}
                                            </span>
                                        ))}
                                    </div>
                                </div>
                            )}
                        </Section>
                    )}

                    {/* Pertenencias específicas */}
                    {e.pertenencias_especificas?.length > 0 && (
                        <Section title="Pertenencia específica">
                            <div className="flex flex-wrap gap-1.5">
                                {e.pertenencias_especificas.map(pe => (
                                    <span key={pe.id} className="px-2 py-0.5 bg-indigo-50 text-indigo-700 rounded-full text-xs font-medium">
                                        {pe.nombre}
                                    </span>
                                ))}
                            </div>
                        </Section>
                    )}

                    {/* RRHH */}
                    {e.rrhh && (
                        <Section title="Recursos Humanos">
                            <dl className="flex flex-col gap-3">
                                <Field label="Empleados" value={e.rrhh.dotacion_formateada} />
                                {e.rrhh.pagina_linkedin && (
                                    <div>
                                        <dt className="text-xs text-gray-500 mb-0.5">LinkedIn</dt>
                                        <dd>
                                            <a
                                                href={e.rrhh.pagina_linkedin}
                                                target="_blank"
                                                rel="noreferrer"
                                                className="text-sm text-blue-600 hover:underline"
                                            >
                                                Ver perfil ↗
                                            </a>
                                        </dd>
                                    </div>
                                )}
                            </dl>
                        </Section>
                    )}

                    {/* Datos financieros */}
                    {e.datos_financieros && (
                        <Section title="Datos financieros">
                            <dl className="flex flex-col gap-3">
                                <Field
                                    label="Cotiza en bolsa"
                                    value={e.datos_financieros.cotizacion_bolsa ? 'Sí' : 'No'}
                                />
                                <Field
                                    label="Resultado neto aprox."
                                    value={e.datos_financieros.resultado_formateado}
                                />
                                {e.datos_financieros.url_pagina_financiera && (
                                    <div>
                                        <dt className="text-xs text-gray-500 mb-0.5">Página financiera</dt>
                                        <dd>
                                            <a
                                                href={e.datos_financieros.url_pagina_financiera}
                                                target="_blank"
                                                rel="noreferrer"
                                                className="text-sm text-blue-600 hover:underline"
                                            >
                                                Ver ↗
                                            </a>
                                        </dd>
                                    </div>
                                )}
                            </dl>
                        </Section>
                    )}
                </div>
            </div>
        </AppLayout>
    )
}
