package com.example.sniper;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.damagesource.DamageType;

public class SniperMod implements ModInitializer {
    public static final String MOD_ID = "sniper";

    /** Ignoriert Ruestung (siehe data/minecraft/tags/damage_type/bypasses_*.json). */
    public static final ResourceKey<DamageType> SNIPER_DAMAGE = damageKey("sniper_shot");
    /** Normaler Schaden, Ruestung wirkt. */
    public static final ResourceKey<DamageType> GUN_DAMAGE = damageKey("gun_shot");

    private static ResourceKey<DamageType> damageKey(String name) {
        return ResourceKey.create(Registries.DAMAGE_TYPE, Identifier.fromNamespaceAndPath(MOD_ID, name));
    }

    @Override
    public void onInitialize() {
        ModItems.init();
        // RPG-Geschosse nach 512 Bloecken entfernen
        ServerTickEvents.END_SERVER_TICK.register(server -> RpgItem.tick());
        ServerLifecycleEvents.SERVER_STOPPED.register(server -> RpgItem.clear());
    }
}
