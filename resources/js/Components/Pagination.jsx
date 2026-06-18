import { Link } from '@inertiajs/react'

export default function Pagination({ links }) {
    if (!links || links.length <= 3) return null

    return (
        <div className="flex items-center justify-center gap-1 mt-6">
            {links.map((link, i) => (
                <Link
                    key={i}
                    href={link.url ?? '#'}
                    preserveScroll
                    className={[
                        'px-3 py-1.5 rounded text-sm border transition-colors',
                        link.active
                            ? 'bg-blue-600 text-white border-blue-600'
                            : link.url
                                ? 'bg-white text-gray-600 border-gray-300 hover:border-blue-400 hover:text-blue-600'
                                : 'bg-white text-gray-300 border-gray-200 cursor-not-allowed',
                    ].join(' ')}
                    dangerouslySetInnerHTML={{ __html: link.label }}
                />
            ))}
        </div>
    )
}
