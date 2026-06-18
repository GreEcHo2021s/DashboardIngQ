import { Link, usePage } from '@inertiajs/react'

export default function AppLayout({ children, title }) {
    const { flash } = usePage().props

    return (
        <div className="min-h-screen bg-gray-50">
            <nav className="bg-white border-b border-gray-200 shadow-sm">
                <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
                    <Link href="/empresas" className="text-lg font-bold text-blue-700 tracking-tight">
                        Sector Químico AR
                    </Link>
                    <div className="flex gap-6 text-sm font-medium text-gray-600">
                        <Link href="/empresas" className="hover:text-blue-700 transition-colors">
                            Empresas
                        </Link>
                    </div>
                </div>
            </nav>

            <div className="max-w-7xl mx-auto px-6 py-8">
                {flash?.success && (
                    <div className="mb-6 px-4 py-3 bg-green-50 border border-green-200 text-green-800 rounded-lg text-sm">
                        {flash.success}
                    </div>
                )}
                {flash?.error && (
                    <div className="mb-6 px-4 py-3 bg-red-50 border border-red-200 text-red-800 rounded-lg text-sm">
                        {flash.error}
                    </div>
                )}
                {children}
            </div>
        </div>
    )
}
