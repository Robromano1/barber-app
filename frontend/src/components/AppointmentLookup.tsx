import { useState } from 'react'

interface AppointmentLookupProps {
  onLookup: (fullName: string, phone: string) => Promise<void>
  error: string | null
}

export function AppointmentLookup({ onLookup, error }: AppointmentLookupProps) {
  const [fullName, setFullName] = useState('')
  const [phone, setPhone] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  const isValid = fullName.trim().length >= 2 && phone.trim().length >= 7

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!isValid || isLoading) return
    setIsLoading(true)
    try {
      await onLookup(fullName.trim(), phone.trim())
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="mx-auto mb-6 max-w-md overflow-hidden rounded-xl border border-barber-gold/30 bg-white shadow-lg">
      <div className="bg-barber-navy px-6 py-4">
        <h2 className="text-center text-lg font-semibold text-barber-cream">
          Welcome, take a seat
        </h2>
        <p className="mt-1 text-center text-xs tracking-wide text-barber-gold">
          Enter your details to view available appointments
        </p>
      </div>
      <form onSubmit={handleSubmit} className="flex flex-col gap-3 p-6">
        <input
          type="text"
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          placeholder="Full name"
          aria-label="Full name"
          className="rounded-lg border border-barber-gold/30 bg-barber-cream/50 px-3 py-2 text-barber-slate focus:border-barber-gold focus:outline-none focus:ring-1 focus:ring-barber-gold"
          required
          minLength={2}
        />
        <input
          type="tel"
          value={phone}
          onChange={(e) => setPhone(e.target.value)}
          placeholder="Phone number"
          aria-label="Phone number"
          className="rounded-lg border border-barber-gold/30 bg-barber-cream/50 px-3 py-2 text-barber-slate focus:border-barber-gold focus:outline-none focus:ring-1 focus:ring-barber-gold"
          required
        />
        {error && (
          <p className="text-sm text-barber-red" role="alert">
            {error}
          </p>
        )}
        <button
          type="submit"
          disabled={!isValid || isLoading}
          className="cursor-pointer rounded-lg bg-barber-gold px-4 py-2.5 font-medium tracking-wide text-barber-dark transition-colors hover:bg-barber-gold-light disabled:cursor-not-allowed disabled:opacity-50"
        >
          {isLoading ? 'Looking up...' : 'View Schedule'}
        </button>
      </form>
    </div>
  )
}
