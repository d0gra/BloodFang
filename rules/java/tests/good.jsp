<html><body>
<p>Hello <c:out value="${param.name}"/></p>
<p>Search: ${fn:escapeXml(param.q)}</p>
</body></html>
