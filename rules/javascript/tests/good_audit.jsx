export function Bio({ user }) {
  return <div dangerouslySetInnerHTML={{__html: DOMPurify.sanitize(user.bio)}} />;
}

export function Site({ user }) {
  return <a href={"/users/" + user.id}>profile</a>;
}
