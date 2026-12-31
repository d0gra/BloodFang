import yaml
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))

class NoAlias(yaml.SafeDumper):
    def ignore_aliases(self, data): return True
def F(p,f): return {'pattern':p,'focus':f}
def sinks(xs): return [x if isinstance(x,dict) else {'pattern':x} for x in xs]
INTS=['int.Parse($X)','Int32.Parse($X)','long.Parse($X)','Guid.Parse($X)','Convert.ToInt32($X)']
base=[
 ('cs.injection.sql','User input is built into a SQL query','critical',[89],
  [F('new SqlCommand($Q, ...)','$Q'),F('new SqliteCommand($Q, ...)','$Q'),F('new NpgsqlCommand($Q, ...)','$Q'),
   F('new MySqlCommand($Q, ...)','$Q'),F('new OleDbCommand($Q, ...)','$Q'),F('new OracleCommand($Q, ...)','$Q'),
   F('$C.CommandText = $Q','$Q'),F('$DB.ExecuteSqlRaw($Q, ...)','$Q'),F('$DB.FromSqlRaw($Q, ...)','$Q'),
   F('$DB.SqlQuery($Q, ...)','$Q'),F('$DB.ExecuteSqlCommand($Q, ...)','$Q'),F('$CONN.Query($Q, ...)','$Q'),
   F('$CONN.Execute($Q, ...)','$Q'),F('$CONN.QueryFirst($Q, ...)','$Q'),F('$CONN.QueryFirstOrDefault($Q, ...)','$Q'),
   F('$CONN.ExecuteScalar($Q, ...)','$Q'),F('new SqlDataAdapter($Q, ...)','$Q')],
  'Input from $SOURCE is built into the query at $SINK, so a caller can read or change other data.',
  'Use parameters (@name with Parameters.AddWithValue, or FromSqlInterpolated).',INTS+['$C.Parameters.AddWithValue(...)']),
 ('cs.injection.os-command','User input reaches a process start','critical',[78],
  [F('Process.Start($X, ...)','$X'),F('Process.Start($P, $A)','$A'),F('new ProcessStartInfo($X, ...)','$X'),F('$PSI.FileName = $X','$X'),F('$PSI.Arguments = $X','$X')],
  'Input from $SOURCE reaches the process started at $SINK, so a caller can run programs.',
  'Run a fixed program and add checked arguments with ArgumentList.',INTS),
 ('cs.injection.ldap','User input is built into an LDAP filter','high',[90],
  [F('$S.Filter = $X','$X'),F('new DirectorySearcher($E, $X, ...)','$X'),F('new DirectorySearcher($X)','$X'),F('new SearchRequest($D, $X, ...)','$X')],
  'Input from $SOURCE is built into the filter at $SINK, so a caller can change who matches.',
  'Escape special characters (*, (, ), \\, NUL) before building the filter.',[ 'Encoder.LdapFilterEncode($X)']),
 ('cs.injection.xpath','User input is built into an XPath query','high',[643],
  [F('$N.SelectNodes($X, ...)','$X'),F('$N.SelectSingleNode($X, ...)','$X'),F('XPathExpression.Compile($X, ...)','$X'),F('$NAV.Evaluate($X, ...)','$X'),F('$NAV.Select($X, ...)','$X')],
  'Input from $SOURCE is built into the XPath at $SINK, so a caller can read other parts of the document.',
  'Use XPath variables with an XsltArgumentList or a custom context.',[]),
 ('cs.path-traversal','User input picks a file path','high',[22,73],
  ['Path.Combine(...)',F('File.ReadAllText($X, ...)','$X'),F('File.ReadAllBytes($X)','$X'),F('File.OpenRead($X)','$X'),
   F('File.Open($X, ...)','$X'),F('File.WriteAllText($X, ...)','$X'),F('File.Delete($X)','$X'),F('File.Exists($X)','$X'),
   F('new FileStream($X, ...)','$X'),F('new StreamReader($X, ...)','$X'),F('PhysicalFile($X, ...)','$X'),F('File($X, ...)','$X'),
   F('Directory.GetFiles($X, ...)','$X'),F('Directory.Delete($X, ...)','$X')],
  'Input from $SOURCE picks the file at $SINK, so ../ or an absolute path can reach other files.',
  'Use Path.GetFileName and check the full path starts with the allowed folder.',['Path.GetFileName($X)']+INTS),
 ('cs.ssrf','User input picks a URL the server fetches','high',[918],
  [F('$H.GetAsync($X, ...)','$X'),F('$H.GetStringAsync($X, ...)','$X'),F('$H.PostAsync($X, ...)','$X'),F('$H.SendAsync($X, ...)','$X'),
   F('new HttpRequestMessage($M, $X)','$X'),F('WebRequest.Create($X)','$X'),F('$W.DownloadString($X)','$X'),F('$W.DownloadData($X)','$X'),
   F('new RestClient($X, ...)','$X'),F('new RestRequest($X, ...)','$X'),F('new Uri($X)','$X')],
  'Input from $SOURCE sets the URL fetched at $SINK, which can reach internal services.',
  'Check the URL scheme and host against an allow list before fetching.',[]),
 ('cs.open-redirect','User input sets a redirect','medium',[601],
  [F('Redirect($X)','$X'),F('RedirectPermanent($X)','$X'),F('$R.Redirect($X, ...)','$X'),F('new RedirectResult($X, ...)','$X')],
  'Input from $SOURCE sets the redirect at $SINK, which can send users to another site.',
  'Use LocalRedirect, or check Url.IsLocalUrl first.',['Url.IsLocalUrl($X)']),
 ('cs.regex.dos','User input is compiled as a regular expression','medium',[1333,400],
  [F('new Regex($X, ...)','$X'),F('Regex.IsMatch($S, $X, ...)','$X'),F('Regex.Match($S, $X, ...)','$X'),F('Regex.Replace($S, $X, ...)','$X')],
  'Input from $SOURCE is used as a pattern at $SINK; a crafted one can hang the request.',
  'Use Regex.Escape on input, and set a match timeout.',['Regex.Escape($X)']),
 ('cs.injection.razor-template','User input is compiled as a Razor template','critical',[94],
  ['Razor.Parse($X, ...)',F('Engine.Razor.RunCompile($X, ...)','$X'),F('$E.Compile($X, ...)','$X')],
  'Input from $SOURCE is compiled as a template at $SINK, which runs C# code on the server.',
  'Keep templates fixed and pass input as the model.',[]),
]
rules=[]; params=[]
for rid,title,sev,cwe,sk,msg,fix,san in base:
    r={'id':rid,'title':title,'severity':sev,'confidence':'high' if sev=='critical' else 'medium','languages':['csharp'],'cwe':cwe,
       'taint':{'sources':[{'model':'csharp.web.request-input'}],'sinks':sinks(sk)},'message':msg,'fix':fix,
       'tests':{'bad':'tests/BadTaint.cs','good':'tests/GoodTaint.cs'}}
    if san: r['taint']['sanitizers']=[{'pattern':p} for p in san]
    rules.append(r)
    p={'id':rid.replace('cs.','cs.param.',1),'title':title.replace('User input','A method parameter'),'severity':'medium' if sev!='medium' else 'low',
       'confidence':'low','languages':['csharp'],'cwe':cwe,'taint':{'sources':[{'any_param':'true'}],'sinks':sinks(sk)},
       'message':msg.replace('Input from $SOURCE','Parameter $SOURCE')+' Check whether callers pass user input.','fix':fix,
       'tests':{'bad':'tests/BadParams.cs','good':'tests/GoodParams.cs'}}
    if san: p['taint']['sanitizers']=[{'pattern':x} for x in san]
    params.append(p)
open(os.path.join(ROOT, 'rules/csharp/taint.yaml'),'w').write('# Request data reaching dangerous .NET APIs.\n'+yaml.dump({'rules':rules},Dumper=NoAlias,sort_keys=False,width=200))
open(os.path.join(ROOT, 'rules/csharp/audit-params.yaml'),'w').write('# Audit mode: any method parameter is treated as outside input.\n'+yaml.dump({'rules':params},Dumper=NoAlias,sort_keys=False,width=200))
