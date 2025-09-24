from django.views.generic import TemplateView

class HomePageView(TemplateView):
    template_name = 'blog.html'
    
class HomePage_detailsView(TemplateView):
    template_name = 'blogIdetails.html'
