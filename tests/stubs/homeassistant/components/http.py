from aiohttp.web import Response
class HomeAssistantView:
    def json(self, data, status=200): return Response(data, status)
    def json_message(self, msg, status=200): return Response({"message": msg}, int(status))
class StaticPathConfig: pass
