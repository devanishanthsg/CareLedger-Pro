export function Container({ as: Element = 'div', className = '', ...props }) {
  return <Element className={('wrap ' + className).trim()} {...props} />
}
