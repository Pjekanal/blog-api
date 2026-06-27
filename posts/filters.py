import django_filters
from .models import Post, Comment, Tag

class PostFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(lookup_expr="icontains")
    status = django_filters.ChoiceFilter(choices=Post.Status.choices)
    tags = django_filters.ModelMultipleChoiceFilter(
        queryset=Tag.objects.all(),
        field_name="tags",
    )
    user = django_filters.NumberFilter(field_name="user__id")
    
    class Meta:
        model = Post
        fields = []
        
class CommentFilter(django_filters.FilterSet):
    user = django_filters.NumberFilter(field_name="user__id")
    post = django_filters.NumberFilter(field_name="post__id")
    
    class Meta:
        model = Comment
        fields = []