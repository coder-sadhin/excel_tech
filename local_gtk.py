import platform

if platform.system() == "Windows":
    gtk_path = r"C:\Program Files\GTK3-Runtime Win64\bin"
    if os.path.exists(gtk_path):
        os.environ['PATH'] = gtk_path + os.pathsep + os.environ.get('PATH', '')
        os.environ['WEASYPRINT_DLL_DIRECTORIES'] = gtk_path