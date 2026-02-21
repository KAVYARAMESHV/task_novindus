from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.http import JsonResponse
from .models import *
from django.views import View
import heapq


# Create your views here.

class CheckFunc(View):
    def get(self, request):
        return HttpResponse("Hello")



# ------------------------

class homepage(View):
    def get(self, request):
        return render(request, 'route/base.html')

class AirportManage(View):

    def get(self, request):
        edit_airport = None

        delete_id = request.GET.get("delete")
        if delete_id:
            Airport.objects.filter(id=delete_id).delete()
            return redirect("airport")

        edit_id = request.GET.get("edit")
        if edit_id:
            edit_airport = Airport.objects.get(id=edit_id)

        airports = Airport.objects.all()

        return render(request, 'airport.html', {
            "airports": airports,
            "edit_airport": edit_airport
        })

    def post(self, request):
        airport_id = request.POST.get("airport_id")
        code = request.POST.get("code")

        if airport_id:
            airport = Airport.objects.get(id=airport_id)
            airport.code = code
            airport.save()
        else:
            Airport.objects.create(code=code)

        return redirect("airport")



class add_route(View):
    def get(self, request):

        # DELETE
        delete_id = request.GET.get("delete")
        if delete_id:
            AirportRoute.objects.filter(id=delete_id).delete()
            return redirect("add_route")
        
        edit_id = request.GET.get("edit")
        edit_route = None
        if edit_id:
            edit_route = AirportRoute.objects.get(id=edit_id)
        
        airports = Airport.objects.all()

        routes = AirportRoute.objects.select_related(
            "source_Airport",
            "destination_airport"
        )

        return render(request, 'route/add_route.html', {
            "airports": airports,
            "routes": routes,
            "edit_route": edit_route
        })
    
    def post(self, request):

        route_id = request.POST.get("route_id")
        source_id = request.POST.get("source_airport")
        destination_id = request.POST.get("destination_airport")
        position = request.POST.get("position")
        duration = request.POST.get("duration")

        source = Airport.objects.get(id=source_id)
        destination = Airport.objects.get(id=destination_id)

        if route_id: 
            route = AirportRoute.objects.get(id=route_id)
            route.source_Airport = source
            route.destination_airport = destination
            route.position = position
            route.duration = duration
            route.save()
        else:  
            AirportRoute.objects.create(
                source_Airport=source,
                destination_airport=destination,
                position=position,
                duration=duration
            )

        return redirect("add_route")
    

class NthNodeView(View):

    def get(self, request):
        airports = Airport.objects.all()
        return render(request, "route/node.html", {
            "airports": airports,
            "result": None
        })

    def post(self, request):
        airports = Airport.objects.all()
        result = None

        root_id = request.POST.get("root")
        direction = request.POST.get("direction")
        n = request.POST.get("n")

        if root_id and direction and n:
            try:
                root = Airport.objects.get(id=root_id)
                n = int(n)

                current = root

                for _ in range(n):
                    route = AirportRoute.objects.filter(
                        source_Airport=current,
                        position=direction
                    ).select_related("destination_airport").first()

                    if not route:
                        current = None
                        break

                    current = route.destination_airport

                result = current

            except (Airport.DoesNotExist, ValueError):
                result = None

        return render(request, "route/node.html", {
            "airports": airports,
            "result": result
        })    
    
class LongestPathView(View):

    def get(self, request):
        return render(request, "route/longest_node.html", {
            "airports": Airport.objects.all(),
            "result": None
        })

    def post(self, request):
        airports = Airport.objects.all()
        result = None

        airport_id = request.POST.get("airport")

        if airport_id:
            start = Airport.objects.get(id=airport_id)

            stack = [(start, 0)]
            max_distance = 0

            while stack:
                node, distance = stack.pop()

                routes = AirportRoute.objects.filter(
                    source_Airport=node
                )

                if not routes:
                    max_distance = max(max_distance, distance)

                for route in routes:
                    stack.append((
                        route.destination_airport,
                        distance + route.duration
                    ))

            result = max_distance

        return render(request, "route/longest_node.html", {
            "airports": airports,
            "result": result
        })
    



class ShortestPathView(View):

    def get(self, request):
        return render(request, "route/shortest_node.html", {
            "airports": Airport.objects.all(),
            "result": None
        })

    def post(self, request):
        airports = Airport.objects.all()
        result = None

        start_id = request.POST.get("start")
        end_id = request.POST.get("end")

        if start_id and end_id:
            start = Airport.objects.get(id=start_id)
            end = Airport.objects.get(id=end_id)

            result = self.find_shortest(start, end, 0)

        return render(request, "route/shortest_node.html", {
            "airports": airports,
            "result": result
        })

    def find_shortest(self, current, target, distance):

        if current == target:
            return distance

        shortest = float("inf")

        routes = AirportRoute.objects.filter(
            source_Airport=current
        )

        for route in routes:
            total = self.find_shortest(
                route.destination_airport,
                target,
                distance + route.duration
            )

            shortest = min(shortest, total)

        return shortest