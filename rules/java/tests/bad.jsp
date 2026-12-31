<html><body>
<%-- expect: java.spring.spel-in-jsp --%>
<spring:eval expression="${param.formula}" var="result"/>
<%-- expect: java.jsp.unescaped-output --%>
<p>Hello <%= request.getParameter("name") %></p>
<%-- expect: java.jsp.unescaped-output --%>
<p>Search: ${param.q}</p>
</body></html>
