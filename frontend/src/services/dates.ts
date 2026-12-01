const formatter = new Intl.DateTimeFormat('sv-SE', {
  timeZone: 'Asia/Shanghai', year: 'numeric', month: '2-digit', day: '2-digit',
  hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
})

export function shanghaiDateTime(iso?: string): string {
  return formatter.format(iso ? new Date(iso) : new Date()).replace(' ', 'T')
}

export function currentMonth(): string { return shanghaiDateTime().slice(0, 7) }
export function toApiDateTime(local: string): string { return `${local}:00+08:00` }
