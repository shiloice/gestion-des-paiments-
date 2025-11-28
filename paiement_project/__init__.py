"""
Bootstrap module for the Django project.

We use PyMySQL as a pure-Python MySQL driver on Windows where compiling
`mysqlclient` can be painful. This module attempts to import PyMySQL and
register it as MySQLdb so Django's MySQL backend works seamlessly.

If you prefer `mysqlclient`, you can remove this shim and install
`mysqlclient` instead.
"""

try:
	import pymysql
	pymysql.install_as_MySQLdb()
except Exception:
	# If PyMySQL is not installed, Django may still work if `mysqlclient`
	# is available. We don't raise here to avoid breaking import on systems
	# where the developer will install the proper driver later.
	pass
