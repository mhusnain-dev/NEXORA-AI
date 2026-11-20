import type { ReactNode } from 'react'
import { statusLabel } from '../config/brand'
import { uiIcons } from './icons'

export function Eyebrow({ children }: { children: ReactNode }) {
  return <span className="nx-label">{children}</span>
}

export function Panel({
  title,
  eyebrow,
  aside,
  children,
  className = '',
  bodyClassName = '',
}: {
  title: string
  eyebrow?: string
  aside?: ReactNode
  children: ReactNode
  className?: string
  bodyClassName?: string
}) {
  return (
    <section className={`nx-card flex min-h-0 flex-col ${className}`}>
      <header className="flex items-start justify-between gap-3 border-b border-line px-5 py-4">
        <div className="min-w-0">
          {eyebrow ? <Eyebrow>{eyebrow}</Eyebrow> : null}
          <h2 className="mt-1 truncate text-[15px] font-semibold text-ivory">{title}</h2>
        </div>
        {aside ? <div className="shrink-0">{aside}</div> : null}
      </header>
      <div className={`min-h-0 flex-1 px-5 py-4 ${bodyClassName}`}>{children}</div>
    </section>
  )
}

export type Tone = 'neutral' | 'emerald' | 'gold' | 'warning' | 'critical' | 'muted'

const toneStyles: Record<Tone, string> = {
  neutral: 'border-line bg-panel-raised/60 text-ivory-muted',
  emerald: 'border-emerald-primary/40 bg-emerald-primary/10 text-emerald-glow',
  gold: 'border-gold/40 bg-gold/10 text-gold-light',
  warning: 'border-warning/40 bg-warning/10 text-warning',
  critical: 'border-critical/50 bg-critical/15 text-negative',
  muted: 'border-line/70 bg-obsidian/40 text-grey-muted',
}

export function StatusPill({
  label,
  tone = 'neutral',
  dot = true,
  title,
}: {
  label: string
  tone?: Tone
  dot?: boolean
  title?: string
}) {
  return (
    <span
      title={title}
      className={`inline-flex items-center gap-2 rounded-full border px-2.5 py-1 font-mono text-[10px] tracking-[0.08em] ${toneStyles[tone]}`}
    >
      {dot ? (
        <span
          aria-hidden="true"
          className={`h-1.5 w-1.5 rounded-full ${
            tone === 'critical'
              ? 'bg-negative'
              : tone === 'warning'
                ? 'bg-warning'
                : tone === 'gold'
                  ? 'bg-gold'
                  : tone === 'emerald'
                    ? 'bg-emerald-primary'
                    : 'bg-grey-muted'
          }`}
        />
      ) : null}
      {label}
    </span>
  )
}

export function StateBlock({
  label,
  detail,
  tone = 'muted',
  icon: Icon = uiIcons.info,
}: {
  label: string
  detail?: string
  tone?: Tone
  icon?: typeof uiIcons.info
}) {
  return (
    <div
      className={`flex min-h-24 flex-col justify-center gap-2 rounded-control border border-dashed px-4 py-3 ${toneStyles[tone]} bg-obsidian/20`}
    >
      <div className="flex items-center gap-2 font-mono text-[11px] tracking-[0.1em]">
        <Icon size={15} strokeWidth={1.6} aria-hidden="true" />
        <span>{label}</span>
      </div>
      {detail ? <p className="max-w-prose text-[12px] leading-relaxed opacity-85">{detail}</p> : null}
    </div>
  )
}

export function KeyValue({
  label,
  value,
  mono = false,
  tone = 'ivory',
}: {
  label: string
  value: ReactNode
  mono?: boolean
  tone?: 'ivory' | 'muted' | 'emerald' | 'gold' | 'warning' | 'critical'
}) {
  const valueTone = {
    ivory: 'text-ivory',
    muted: 'text-ivory-muted',
    emerald: 'text-emerald-glow',
    gold: 'text-gold-light',
    warning: 'text-warning',
    critical: 'text-negative',
  }[tone]
  return (
    <div className="flex items-baseline justify-between gap-4 border-b border-line/60 py-2 last:border-0">
      <span className="nx-label">{label}</span>
      <span className={`${mono ? 'nx-num' : 'font-display'} text-[13px] ${valueTone}`}>{value}</span>
    </div>
  )
}

export function PageHeader({
  eyebrow,
  title,
  description,
  aside,
}: {
  eyebrow: string
  title: string
  description: string
  aside?: ReactNode
}) {
  return (
    <div className="flex flex-wrap items-end justify-between gap-5 pb-7">
      <div className="max-w-2xl">
        <Eyebrow>{eyebrow}</Eyebrow>
        <h1 className="mt-2 text-[28px] font-semibold leading-tight text-ivory md:text-[34px]">
          {title}
        </h1>
        <p className="mt-2 text-[13px] leading-relaxed text-ivory-muted">{description}</p>
      </div>
      {aside ? <div className="flex flex-wrap items-center gap-2">{aside}</div> : null}
    </div>
  )
}

export function RouteLink({
  to,
  children,
  className = '',
}: {
  to: string
  children: ReactNode
  className?: string
}) {
  return (
    <a
      href={to}
      className={`inline-flex items-center gap-1.5 text-[12px] text-emerald-glow transition-colors duration-300 hover:text-gold-light ${className}`}
    >
      {children}
      <uiIcons.external size={12} strokeWidth={1.6} aria-hidden="true" />
    </a>
  )
}

export function EmptySignalNotice() {
  return (
    <StateBlock
      label={statusLabel.noSignal}
      detail="No signal has been published. Signal publication requires a separate owner decision after the shadow runs."
      icon={uiIcons.circleOff}
    />
  )
}
