export function Container({ as: Element = 'div', narrow = false, className = '', ...props }) {
  const classes = ['wrap', narrow && 'wrap--narrow', className].filter(Boolean).join(' ')
  return <Element className={classes} {...props} />
}
