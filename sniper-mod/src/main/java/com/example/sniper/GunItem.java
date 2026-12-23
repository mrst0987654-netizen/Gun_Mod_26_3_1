package com.example.sniper;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;

import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * Allgemeine Hitscan-Waffe. Keine Munition, keine Haltbarkeit.
 * Der Schaden wird ausschliesslich auf dem Server berechnet.
 */
public class GunItem extends Item {
    private final GunStats stats;

    public GunItem(Properties properties, GunStats stats) {
        super(properties);
        this.stats = stats;
    }

    private record Hit(Entity entity, Vec3 pos, double distSq) {}

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        boolean hasCooldown = stats.cooldownTicks() > 0;

        if (hasCooldown && player.getCooldowns().isOnCooldown(stack)) {
            return InteractionResult.FAIL;
        }
        if (stats.automatic()) {
            // Dauerfeuer: Item "benutzen" und in onUseTick jeden Tick schiessen
            player.startUsingItem(hand);
            return InteractionResult.CONSUME;
        }
        if (level instanceof ServerLevel serverLevel) {
            fire(serverLevel, player, 1);
        }
        if (hasCooldown) {
            player.getCooldowns().addCooldown(stack, stats.cooldownTicks());
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public int getUseDuration(ItemStack stack, LivingEntity entity) {
        return stats.automatic() ? 72000 : 0;
    }

    @Override
    public void onUseTick(Level level, LivingEntity entity, ItemStack stack, int remainingUseDuration) {
        if (stats.automatic() && level instanceof ServerLevel serverLevel && entity instanceof Player player) {
            if (stats.intervalTicks() > 1 && remainingUseDuration % stats.intervalTicks() != 0) {
                return;
            }
            fire(serverLevel, player, stats.shotsPerTick());
        }
    }

    /** @param volleys wie oft in diesem Tick geschossen wird (Effekte/Sound nur einmal pro Tick) */
    private void fire(ServerLevel level, Player player, int volleys) {
        Vec3 from = player.getEyePosition();
        Vec3 look = player.getLookAngle();
        Vec3 muzzle = from.add(look.scale(1.2D)).add(0.0D, -0.12D, 0.0D);
        RandomSource random = player.getRandom();

        Holder<DamageType> type = level.registryAccess()
                .lookupOrThrow(Registries.DAMAGE_TYPE)
                .getOrThrow(stats.damageType());
        DamageSource source = new DamageSource(type, player, player);

        for (int v = 0; v < volleys; v++) {
            for (int i = 0; i < stats.pellets(); i++) {
                Vec3 dir = applySpread(look, random);
                // Flugspur nur fuer den ersten Strahl des Ticks, sonst werden es zu viele Partikel
                shootRay(level, source, from, muzzle, dir, v == 0);
            }
        }

        // Muendungsfeuer + Sound (einmal pro Schuss)
        level.sendParticles(ParticleTypes.ELECTRIC_SPARK, muzzle.x, muzzle.y, muzzle.z, 6, 0.04D, 0.04D, 0.04D, 0.01D);
        level.sendParticles(ParticleTypes.END_ROD, muzzle.x, muzzle.y, muzzle.z, 3, 0.02D, 0.02D, 0.02D, 0.02D);
        level.playSound(null, player.getX(), player.getEyeY(), player.getZ(),
                stats.sound(), SoundSource.PLAYERS, stats.volume(), stats.pitch());
    }

    private Vec3 applySpread(Vec3 dir, RandomSource random) {
        if (stats.spread() <= 0.0F) {
            return dir;
        }
        double s = stats.spread() * 0.01745D; // Grad -> Bogenmass (grob)
        return dir.add(random.nextGaussian() * s, random.nextGaussian() * s, random.nextGaussian() * s).normalize();
    }

    private void shootRay(ServerLevel level, DamageSource source, Vec3 from, Vec3 muzzle, Vec3 dir, boolean visuals) {
        Vec3 to = from.add(dir.scale(stats.range()));

        // 1) Block-Treffer begrenzt den Strahl
        BlockHitResult blockHit = level.clip(new ClipContext(from, to,
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, source.getEntity()));
        Vec3 end = blockHit.getType() == HitResult.Type.MISS ? to : blockHit.getLocation();

        // 2) Alle Lebewesen auf dem Strahl sammeln und nach Entfernung sortieren
        List<Hit> hits = new ArrayList<>();
        AABB search = new AABB(from, end).inflate(1.0D);
        for (Entity e : level.getEntities(source.getEntity(), search, x -> x.isPickable() && !x.isSpectator())) {
            AABB box = e.getBoundingBox().inflate(e.getPickRadius());
            Vec3 pos;
            if (box.contains(from)) {
                pos = from;
            } else {
                Optional<Vec3> clip = box.clip(from, end);
                if (clip.isEmpty()) {
                    continue;
                }
                pos = clip.get();
            }
            hits.add(new Hit(e, pos, from.distanceToSqr(pos)));
        }
        hits.sort(Comparator.comparingDouble(Hit::distSq));

        // 3) Schaden verteilen
        Vec3 impact = end;
        if (!hits.isEmpty()) {
            if (stats.pierce()) {
                for (Hit h : hits) {
                    damage(level, source, h.entity());
                }
            } else {
                Hit first = hits.getFirst();
                damage(level, source, first.entity());
                impact = first.pos();
            }
        }

        // 4) Flugspur + Einschlag
        if (!visuals) {
            return;
        }
        double length = Math.min(muzzle.distanceTo(impact), 64.0D);
        Vec3 step = impact.subtract(muzzle).normalize();
        double spacing = stats.pellets() > 1 ? 3.0D : 1.5D;
        for (double d = 1.0D; d < length; d += spacing) {
            Vec3 p = muzzle.add(step.scale(d));
            level.sendParticles(stats.tracer(), p.x, p.y, p.z, 1, 0.0D, 0.0D, 0.0D, 0.0D);
        }
        level.sendParticles(ParticleTypes.CRIT, impact.x, impact.y, impact.z, 4, 0.1D, 0.1D, 0.1D, 0.15D);
    }

    private void damage(ServerLevel level, DamageSource source, Entity target) {
        // Mehrfachtreffer (Schrotkugeln, Schnellfeuer) zaehlen voll dank des Tags bypasses_cooldown
        target.hurtServer(level, source, stats.damage());
    }
}
