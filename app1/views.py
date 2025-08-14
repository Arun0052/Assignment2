from rest_framework import viewsets
from .models import Product
from .serializers import ProductSerializer
from rest_framework.response import Response
from django.db.models import Max, Min, Count
from django.core.cache import cache



class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            "status": "success",
            "count": len(serializer.data),
            "data": serializer.data
        })

    def get(self, request):
        # Use query params to make unique cache key
        query_params = request.GET.urlencode() or "all"
        cache_key = f"product_analytics_{query_params}"

        # Check if cached data exists
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(cached_data)

        # Otherwise, compute analytics
        category = request.GET.get("category")
        queryset = Product.objects.all()
        if category:
            queryset = queryset.filter(category=category)

        analytics_data = queryset.aggregate(
            max_price=Max('price'),
            min_price=Min('price'),
            total_products=Count('id')
        )

        response_data = {
            "category": category if category else "All",
            "max_price": analytics_data["max_price"],
            "min_price": analytics_data["min_price"],
            "total_products": analytics_data["total_products"]
        }

        # Store in cache for 5 minutes
        cache.set(cache_key, response_data, timeout=300)

        return Response(response_data)
    # def get(self, request):
    #     category = request.GET.get("category")
    #     queryset = Product.objects.all()
    #
    #     if category:
    #         queryset = queryset.filter(category=category)
    #
    #     analytics_data = queryset.aggregate(
    #         max_price=Max('price'),
    #         min_price=Min('price'),
    #         total_products=Count('id')
    #     )
    #
    #     return Response({
    #         "category": category if category else "All",
    #         "max_price": analytics_data["max_price"],
    #         "min_price": analytics_data["min_price"],
    #         "total_products": analytics_data["total_products"]
    #     })
