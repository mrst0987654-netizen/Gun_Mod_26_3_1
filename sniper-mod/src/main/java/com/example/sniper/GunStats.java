package com.example.sniper;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageType;

/**
 * Alle Werte einer Waffe an einer Stelle - hier kannst du balancen.
 *
 * @param damage        Schaden pro Treffer (pro Schrotkugel)
 * @param range         Reichweite in Bloecken
 * @param pellets       Anzahl Projektile pro Schuss
 * @param spread        Streuung (ungefaehr Grad), 0 = perfekt praezise
 * @param cooldownTicks Wartezeit zwischen Schuessen (20 Ticks = 1 Sekunde), 0 = keine
 * @param pierce        true = Schuss geht durch alle Lebewesen (nicht durch Bloecke)
 * @param automatic     true = Dauerfeuer, solange die rechte Maustaste gehalten wird
 * @param shotsPerTick  Schuesse pro Tick im Dauerfeuer (20 Ticks = 1 Sekunde)
 * @param intervalTicks Dauerfeuer: nur alle N Ticks schiessen (1 = jeden Tick, 2 = 10 Schuesse/s)
 */
public record GunStats(
        float damage,
        double range,
        int pellets,
        float spread,
        int cooldownTicks,
        boolean pierce,
        ResourceKey<DamageType> damageType,
        SoundEvent sound,
        float volume,
        float pitch,
        SimpleParticleType tracer,
        boolean automatic,
        int shotsPerTick,
        int intervalTicks
) {
    /** Kompatibler Konstruktor fuer Einzelschuss-Waffen. */
    public GunStats(float damage, double range, int pellets, float spread, int cooldownTicks, boolean pierce,
                    ResourceKey<DamageType> damageType, SoundEvent sound, float volume, float pitch,
                    SimpleParticleType tracer) {
        this(damage, range, pellets, spread, cooldownTicks, pierce, damageType, sound, volume, pitch, tracer, false, 1, 1);
    }

    public static final GunStats SNIPER = new GunStats(200000.0F, 512.0D, 1, 0.0F, 0, false,
            SniperMod.SNIPER_DAMAGE, SoundEvents.BREEZE_DEATH, 4.0F, 0.6F, ParticleTypes.END_ROD);

    public static final GunStats PISTOL = new GunStats(800.0F, 128.0D, 1, 0.6F, 0, false,
            SniperMod.GUN_DAMAGE, SoundEvents.FIREWORK_ROCKET_BLAST, 1.5F, 1.7F, ParticleTypes.END_ROD);

    public static final GunStats SHOTGUN = new GunStats(1600.0F, 256.0D, 8, 5.0F, 0, false,
            SniperMod.GUN_DAMAGE, SoundEvents.BREEZE_DEATH, 3.0F, 0.7F, ParticleTypes.END_ROD);

    public static final GunStats RIFLE = new GunStats(1500.0F, 128.0D, 1, 1.0F, 0, false,
            SniperMod.GUN_DAMAGE, SoundEvents.BREEZE_SHOOT, 1.5F, 1.6F, ParticleTypes.END_ROD);

    public static final GunStats RAILGUN = new GunStats(16000.0F, 512.0D, 1, 0.0F, 0, true,
            SniperMod.GUN_DAMAGE, SoundEvents.BEACON_ACTIVATE, 2.0F, 2.0F, ParticleTypes.ELECTRIC_SPARK);

    /** Minigun: 2.000.000 Schaden, 10 Schuesse pro Tick = 200 Schuesse pro Sekunde, 512 Bloecke Reichweite. */
    public static final GunStats MINIGUN = new GunStats(2000000.0F, 512.0D, 1, 0.0F, 0, false,
            SniperMod.SNIPER_DAMAGE, SoundEvents.BREEZE_SHOOT, 1.2F, 1.9F, ParticleTypes.ELECTRIC_SPARK, true, 10, 1);

}
