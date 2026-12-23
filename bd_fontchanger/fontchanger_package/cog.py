from typing import TYPE_CHECKING

from discord import app_commands
from discord.ext import commands

from PIL import ImageFont

from ballsdex.core.image_generator import renderer_default

if TYPE_CHECKING:
    from ballsdex.core.bot import BallsDexBot

from ..models import Font, FontType


class FontchangerCog(commands.Cog):
    originals: dict[FontType, ImageFont.FreeTypeFont]

    def __init__(self, bot: "BallsDexBot"):
        self.bot = bot

    async def cog_load(self):
        self.originals = {
            FontType.TITLE: renderer_default.title_font,
            FontType.ABILITY_NAME: renderer_default.capacity_name_font,
            FontType.ABILITY_DESC: renderer_default.capacity_description_font,
            FontType.STATS: renderer_default.stats_font,
            FontType.CREDITS: renderer_default.credits_font,
        }

        await self.monkeypatch()

    async def monkeypatch(self):
        renderer_default.title_font = self.originals[FontType.TITLE]
        renderer_default.capacity_name_font = self.originals[FontType.ABILITY_NAME]
        renderer_default.capacity_description_font = self.originals[FontType.ABILITY_DESC]
        renderer_default.stats_font = self.originals[FontType.STATS]
        renderer_default.credits_font = self.originals[FontType.CREDITS]

        async for font in Font.objects.all():
            truetype = ImageFont.truetype(font.file.path, font.size)
            match font.role:
                case FontType.TITLE:
                    renderer_default.title_font = truetype
                case FontType.ABILITY_NAME:
                    renderer_default.capacity_name_font = truetype
                case FontType.ABILITY_DESC:
                    renderer_default.capacity_description_font = truetype
                case FontType.STATS:
                    renderer_default.stats_font = truetype
                case FontType.CREDITS:
                    renderer_default.credits_font = truetype

    @commands.command()
    @commands.is_owner()
    async def fontchanger_reloadconf(self, ctx: commands.Context["BallsDexBot"]):
        await self.monkeypatch()
        await ctx.reply("Sucessfully applied fonts!")
