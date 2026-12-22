from urllib.parse import parse_qs, urlparse

from django.conf import settings
from django.db import models


class Cours(models.Model):
    titre = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    categorie = models.CharField(max_length=60, blank=True)
    est_publie = models.BooleanField(default=False)
    date_creation = models.DateField(auto_now_add=True)
    enseignant = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="cours_enseignes", limit_choices_to={"role": "enseignant"},
    )

    class Meta:
        verbose_name_plural = "cours"

    def __str__(self):
        return self.titre

    @property
    def total_modules(self):
        return Module.objects.filter(section__cours=self).count()

    @property
    def initial_letter(self):
        return self.titre[0].upper() if self.titre else "C"

    @property
    def theme_color(self):
        cat = (self.categorie or "").lower()
        titre = (self.titre or "").lower()
        if "machine" in cat or "ia" in cat or "data" in cat or "machine" in titre:
            return {
                "header_bg": "background: linear-gradient(135deg, #ea9e3b 0%, #cf801c 100%);",
                "accent": "#ea9e3b",
                "badge_bg": "rgba(255, 255, 255, 0.25)",
                "watermark": "rgba(255, 255, 255, 0.18)"
            }
        elif "math" in cat or "stat" in cat:
            return {
                "header_bg": "background: linear-gradient(135deg, #e36a4f 0%, #c84d31 100%);",
                "accent": "#e36a4f",
                "badge_bg": "rgba(255, 255, 255, 0.25)",
                "watermark": "rgba(255, 255, 255, 0.18)"
            }
        elif "info" in cat or "django" in cat or "dev" in cat:
            return {
                "header_bg": "background: linear-gradient(135deg, #248277 0%, #175e55 100%);",
                "accent": "#248277",
                "badge_bg": "rgba(255, 255, 255, 0.25)",
                "watermark": "rgba(255, 255, 255, 0.18)"
            }
        else:
            return {
                "header_bg": "background: linear-gradient(135deg, #38708f 0%, #224d67 100%);",
                "accent": "#38708f",
                "badge_bg": "rgba(255, 255, 255, 0.25)",
                "watermark": "rgba(255, 255, 255, 0.18)"
            }


class Section(models.Model):
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name="sections")
    titre = models.CharField(max_length=150)
    ordre = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["ordre"]

    def __str__(self):
        return self.titre


class Module(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name="modules")
    titre = models.CharField(max_length=150)
    ordre = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["ordre"]

    def __str__(self):
        return self.titre


class Contenu(models.Model):
    TYPES = [("texte", "Texte"), ("pdf", "PDF"), ("video", "Vidéo")]
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="contenus")
    type_contenu = models.CharField(max_length=10, choices=TYPES)
    texte = models.TextField(blank=True)
    fichier_pdf = models.FileField(upload_to="pdf/", blank=True)
    url_video = models.URLField(blank=True)

    def __str__(self):
        return f"{self.module} ({self.type_contenu})"

    @property
    def youtube_embed_url(self):
        """Return a safe YouTube embed URL for watch/youtu.be/embed links, or None."""
        if not self.url_video:
            return None
        parsed = urlparse(self.url_video.strip())
        host = parsed.netloc.lower()
        video_id = None
        if "youtu.be" in host:
            video_id = parsed.path.strip("/").split("/")[0]
        elif "youtube.com" in host or "youtube-nocookie.com" in host:
            if parsed.path.startswith("/embed/"):
                video_id = parsed.path.split("/embed/", 1)[1].split("/")[0]
            elif parsed.path == "/watch":
                video_id = parse_qs(parsed.query).get("v", [None])[0]
            elif parsed.path.startswith("/shorts/"):
                video_id = parsed.path.split("/shorts/", 1)[1].split("/")[0]
        if video_id and all(c.isalnum() or c in "-_" for c in video_id):
            return f"https://www.youtube.com/embed/{video_id}"
        return None


class Inscription(models.Model):
    MODES = [("auto", "Auto"), ("manuelle", "Manuelle")]
    etudiant = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="inscriptions", limit_choices_to={"role": "etudiant"},
    )
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name="inscriptions")
    date_inscription = models.DateField(auto_now_add=True)
    mode = models.CharField(max_length=10, choices=MODES, default="auto")
    modules_consultes = models.ManyToManyField(Module, blank=True, related_name="inscriptions")

    class Meta:
        unique_together = ("etudiant", "cours")

    def __str__(self):
        return f"{self.etudiant} → {self.cours}"

    @property
    def total_modules(self):
        return self.cours.total_modules

    @property
    def nb_modules_consultes(self):
        return self.modules_consultes.count()

    @property
    def progression_pourcentage(self):
        total = self.total_modules
        if total == 0:
            return 0
        return min(100, round((self.nb_modules_consultes / total) * 100))

    @property
    def prochain_module(self):
        consultes_ids = self.modules_consultes.values_list('id', flat=True)
        return (
            Module.objects.filter(section__cours=self.cours)
            .exclude(id__in=consultes_ids)
            .order_by('section__ordre', 'ordre')
            .first()
        )