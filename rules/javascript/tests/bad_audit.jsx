export function Bio({ user }) {
  // expect: js.react.dangerous-html
  return <div dangerouslySetInnerHTML={{__html: user.bio}} />;
}

export function Site({ user }) {
  // expect: js.react.href-variable
  return <a href={user.website}>site</a>;
}
